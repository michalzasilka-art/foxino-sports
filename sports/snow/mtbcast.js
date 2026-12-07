// MOUNTAIN BIKE CLASS RACE: the teacher's whiteboard (2026-12-02, Michal through the Prompt Queue: "the teacher side works like an F1 /
// motorsport TV broadcast; it doesn't show questions; it cuts cinematically between the players from different camera angles, showing how each
// rider is doing, including crashes when they answer wrong; the leaderboard on the left, F1-style, with quick animations for position changes
// and streaks"; the look from the ChatGPT design in Foxino Sports/Mountain Bike/Class Race design).
// Loaded by mtb.js in ?cast=1. Every phone rides its own race (mtb.js ?cls=1) and sends its state about 4 times a second through the teacher's
// page (/sports/mtbclass/host.html), which posts it in here: {cast:'players', list}, {cast:'st', id, st}, {cast:'gone'|'back', id},
// {cast:'go'}, {cast:'end'}, {cast:'again'}. Up: {cast:'ready'}, {cast:'pos', list:[[id, place]], n} every second, {cast:'done', list}.
// The riders are copies of the four Tripo ride files (shared meshes and textures); only the 5 nearest the camera are drawn in 3D (the 100k
// budget), the rest show as name tags. The live order is the order on the trail; the gaps are measured like F1 (the time since the leader
// passed the same spot). Test: ?cast=1&fake=12 (12 riders ride by themselves).
// (2026-12-04, Session 2, Prompt Queue "class race fixes", after the 20-phone classroom test: riders lagged ~3.5 m, froze and surged when a
// phone's updates were late, stepped back, and snapped over 25 m; a dropped phone vanished as OUT for good; with the teacher's tab hidden the
// standings and the finish stopped. Now: each state sits on a timeline from the phone's own timestamp (a late one is extrapolated further,
// an older one is skipped); riders catch up at the phone's speed plus a little, never step back while riding, and anything far off is placed
// under a camera cut; a dropped phone shows "WIFI…" for 2 minutes before it is OUT; standings and the finish run once a second while hidden)
let X = null, E = null, THREE = null, S = null, M = null;
const R = new Map();   // id → rider
const PH = { phase: 'grid', goW: 0, endW: 0, doneSent: false, resT: 0 };
const COLS = ['#ffcf3a', '#ff6b8b', '#53d3ff', '#7ee06a', '#c38bff', '#ff9b3d', '#3df0c4', '#ff5f5f', '#9fb4ff', '#ffe066', '#f78fe0', '#6be1a7', '#ffb37a', '#7fd0ff', '#d8ff6a', '#ff8fb1', '#b5a3ff', '#5ee6e6', '#ffd29a', '#a6f08b'];
const SLOTS = [-1.65, -0.55, 0.55, 1.65], MAXFULL = 4, MARK = 4;
const HEADS = { fox: 'head-fox', rob: 'head-rob', bear: 'head-bear', hare: 'head-hare', cat: 'head-cat', raccoon: 'head-raccoon', otter: 'head-otter', panda: 'head-panda' };
const BMAP_W = 300, BMAP_H = 84, BMAP_K = 1.05;   // (the board's map window: about 285 m of trail across)
const START_HOLD = 10000;   /* (ms after GO with no camera cut) */
const KINDS = ['CHASE CAM', 'TRACKSIDE CAM', 'FRONT CAM', 'HELI CAM', 'ONBOARD CAM'];
const esc = (t) => String(t ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const now = () => performance.now();
// (2026-12-04, Michal with a screen recording: "you are rendering every new shot every time you switch even though you already rendered it or
// loaded it") every cut used to pull the trees in to the nearest ones and send all riders but one back to their light models, and the picture then
// filled up again over a second or two. A new shot now starts from what the shot before it was showing at that place (a quarter lighter, so its
// first frame is safe), keeps the riders as they were, and mtb.js settles the tree distance within a dozen frames.
const FULLMEM = {};   /* (how many full rider models each kind of shot could carry the last time: a wide helicopter shot sees the whole pack, an onboard one a rider or two) */
let shot = null, lastKind = '', ui = null, standT = 0, towerT = 0, V = null, V2 = null, V3 = null, fake = null, nextIdx = 0;

function post(m) { try { if (window.parent !== window) window.parent.postMessage(m, '*'); } catch (e) { /* gone */ } }

// ---------- start ----------
async function start(e, x) {
  E = e; X = x; THREE = x.THREE; S = x.S; M = x.M; V = new THREE.Vector3(); V2 = new THREE.Vector3(); V3 = new THREE.Vector3();
  // (tests) what the whiteboard shows for each rider: where, in the air or not, which clip at what pace, a fall's roll, the caption on camera
  window.MTBCAST = { riders: () => [...R.values()].map((r) => { const a = r.R && r.R.acts[r.R.cur]; return { name: r.name, s: +r.st.s.toFixed(2), y: +r.st.y.toFixed(2), air: r.st.air, clip: r.R && r.R.cur, pace: a ? +a.timeScale.toFixed(3) : null, roll: r.st.roll, jq: !!(r.net && r.net.jq), crash: !!(r.net && r.net.crash), onCam: !!(shot && shot.id === r.id), x: r.R ? +r.R.root.position.x.toFixed(3) : null, z: r.R ? +r.R.root.position.z.toFixed(3) : null, ry: r.R ? +r.R.root.position.y.toFixed(3) : null, d: +M.dFor(r.st, r.st.s).toFixed(3), off: +(r.st.off || 0).toFixed(3), slot: r.st.slot, lane: r.st.lane, fork: X.forkAt(r.st.s), fw: +X.forkW(r.st.s).toFixed(3), base: +M.dFor({ ...r.st, slot: SLOTS[r.homeI ?? 0], off: 0 }, r.st.s).toFixed(3), li: r.st.li, home: r.homeI, sNet: r.net ? r.net.s : null, dly: r.dlyC != null ? Math.round(r.dlyC) : null, pred: +(r.pred || 0).toFixed(2), id: r.id, rider: r.rider, helm: r.helm, worn: r.R ? X.helmInfo(r.R) : null }; }), caption: () => (ui && ui.lev ? ui.lev.textContent : ''),
    // (2026-12-06, tests) how smooth the riders move on the board: per drawn frame, along the trail; fakes also know where they really are
    smooth: () => smoothSum(), smoothReset: () => { SM.n = 0; SM.back = 0; SM.jolt = 0; SM.jC = 0; SM.jT = 0; SM.jO = 0; SM.accSum = 0; SM.acc = []; SM.lag = []; SM.freeze = 0; SM.snap = 0; SM.frames = 0; SM.dtSum = 0; SM.dly = []; } };
  S.phase = 'ride'; S.s = -14; S.v = 0;
  if (S.signs) S.signs.forEach((row) => row.forEach((sg) => M.paintSign(sg, '')));   // (each phone has its own words on the signs)
  buildUi();
  S.forkFlow = null; X.placeKicks(); X.mapKicks(ui.kicks);   /* (the right paths' second kickers: placed when the teacher's page gives the race's seed) */
  addEventListener('message', (ev) => { if (ev.source !== window.parent) return; const m = ev.data; if (m && typeof m === 'object' && m.cast) onMsg(m); });
  addEventListener('resize', () => { towerT = 0; });
  const nf = Math.min(20, +(new URLSearchParams(location.search).get('fake') || 0));
  if (nf > 0) { setSeed((Math.random() * 4294967295) >>> 0); startFake(nf); }
  post({ cast: 'ready' }); if (nf > 0) post({ cast: 'fakes', list: [...R.values()].map((r) => ({ id: r.id, name: r.name, rider: r.rider, helm: r.helm })) });   /* (the demo without phones: the teacher's lobby shows the test riders too) */
  window.CAST = { R, PH, shot: () => shot, order, results, end: endRace };
  // (2026-12-04) a hidden tab draws no frames: the standings and the finish go on from here, once a second
  setInterval(() => { if (PH.frameT && now() - PH.frameT < 1500) return; standings(); finishCheck(1); }, 1000);
}

// (2026-12-06 night) the class race's seed (the same on every phone): which path is right at each fork, so the board shows the right path's
// second kicker where the phones have it
function setSeed(seed) { const rng = X.mulb(seed >>> 0); S.forkFlow = X.FORKS.map(() => Math.floor(rng() * 3)); X.placeKicks(); X.mapKicks(ui.kicks); }
function onMsg(m) {
  if (m.cast === 'players') { if (!fake) setPlayers(m.list || []); }   /* (?fake=N from the teacher's page: the test riders stay) */
  else if (m.cast === 'st') netState(m.id, m.st || {});
  else if (m.cast === 'gone') { const r = R.get(m.id); if (r) { if (PH.phase === 'grid') { r.gone = true; removeRider(r); } else if (!r.gone) r.lost = r.lost || now(); } }   /* (in the race: reconnecting, OUT only after 2 minutes) */
  else if (m.cast === 'back') { const r = R.get(m.id); if (r) { r.gone = false; r.lost = 0; } }
  else if (m.cast === 'seed') setSeed(m.seed);
  else if (m.cast === 'go') go();
  else if (m.cast === 'end') endRace();
  else if (m.cast === 'again') again();
}

// ---------- the riders ----------
function setPlayers(list) {
  const ids = new Set();
  for (const p of list) { ids.add(p.id); let r = R.get(p.id);
    if (!r) { r = { id: p.id, name: String(p.name || 'Rider').slice(0, 12).toUpperCase(), rider: HEADS[p.rider] ? p.rider : 'fox', helm: p.helm | 0, idx: nextIdx++, R: null, net: null, at: 0, gone: false,
        st: { s: -14, slot: 0, lane: 1, off: 0, keepSlot: true, li: null, air: false, y: 0, vy: 0, v: 0, wob: 0, lean: 0, fin: false }, pass: [], passI: 0, right: 0, asked: 0, streak: 0, pts: 0, fin: false, finW: 0, ev: null, lastShown: -1e9, place: 0, arrow: { d: 0, t: 0 } };
      r.col = COLS[r.idx % COLS.length]; R.set(p.id, r); addRiderUi(r);
      castModel(r); }
    else { r.gone = false; r.name = String(p.name || r.name).slice(0, 12).toUpperCase();
      // (2026-12-06) a new rider picked in the lobby: the new model (it used to keep the first one); a new helmet colour: repainted at once
      if (HEADS[p.rider] && p.rider !== r.rider && PH.phase === 'grid') { r.rider = p.rider; r.helm = p.helm | 0; if (r.R) E.scene.remove(r.R.root); r.R = null; castModel(r); const av = r.row && r.row.querySelector('.av'); if (av) av.style.backgroundImage = `url(ui/mtb/${HEADS[r.rider]}.webp)`; }
      else if ((p.helm | 0) !== r.helm) { r.helm = p.helm | 0; if (r.R) X.helmSet(r.R, r.rider, r.helm); } } }
  for (const r of [...R.values()]) if (!ids.has(r.id)) { if (PH.phase === 'grid') removeRider(r); else r.gone = true; }
  regrid(); towerT = 0; needWarm();
}
// each rider's light whiteboard model, wearing the player's helmet colour (mtb-helmet.js; the class host hands out the numbers)
function castModel(r) { const want = r.rider; X.makeRider(E, X.RIDER_FILES[want], { cast: false, lite: true, helm: r.helm }).then((mod) => { if (!R.has(r.id) || r.rider !== want || r.R) { E.scene.remove(mod.root); return; } if ((mod.helm | 0) !== r.helm) X.helmSet(mod, want, r.helm); r.R = mod; mod.root.visible = false; mod.play('idle_start', 0); needWarm(); }).catch((err) => { console.warn('cast rider', err); r.failed = true; needWarm(); }); }
function removeRider(r) { R.delete(r.id); if (r.R) E.scene.remove(r.R.root); r.row && r.row.remove(); r.tag && r.tag.remove(); r.dot && r.dot.remove(); regrid(); needWarm(); }
// (2026-12-07, Michal: "the start is rendering in every shot and is really laggy ... make everything load on the PC and phones first before start")
// the riders' models come after the whiteboard's own warm-up (perf.js), and each of them is drawn in four ways during the race: near (full body,
// spoked wheels), far (the light body), and with the far wheels; the first time each way showed, the graphics chip built its shaders and took
// the new shapes: up to 3 s frozen on the first shots after GO. Now, in the lobby, every rider is drawn once in all four ways (behind the lobby,
// nobody sees it), and the teacher's START waits until that is done (cast 'models': loaded / all, ok)
let warmTm = 0, warmOK = false;
function needWarm() { warmOK = false; clearTimeout(warmTm); warmTm = setTimeout(doWarm, 300); reportModels(); }
function reportModels() { const L = [...R.values()]; post({ cast: 'models', n: L.filter((r) => r.R || r.failed).length, of: L.length, ok: warmOK && L.every((r) => r.R || r.failed) }); }
// each graphics level the governor may step to mid-race has its own shaders (1: no post effects, 0: plain screen, no shadows): the riders are drawn at all
const warmLevels = () => { const G = E.POSTFX.GFX; return G && !G.forced ? [null, 1, 0].filter((l) => l == null || l < G.level) : [null]; };
function atLevel(lvl, run) { if (lvl == null) return run(); const G = E.POSTFX.GFX, Rn = E.renderer, l = G.level, t = G.t, sh = Rn.shadowMap.enabled, rt = Rn.getRenderTarget();
  G.level = lvl; G.t = 0; Rn.shadowMap.enabled = lvl > 0; try { Rn.setRenderTarget(lvl > 0 ? E.POSTFX.target() : null); run(); } finally { G.level = l; G.t = t; Rn.shadowMap.enabled = sh; Rn.setRenderTarget(rt); } }
function doWarm() {
  const L = [...R.values()]; if (!L.every((r) => r.R || r.failed)) { reportModels(); return; }   /* (the last model's arrival calls again) */
  // the shadows of what only shows during the race: the trees round the rider on camera (mtb.js lod: only those cast one) and the animals
  // (the eagle, the deer: hidden in the lobby). Each kind built its shadow shader the first time it came into a shot (1-3 s frozen on a slow PC);
  // one of every kind casts in a hidden frame here
  if (PH.phase === 'grid' && L.length) { const seen = new Set(), keepT = [], near = new Set();
    for (const C of S.chunks) if (C) for (const g of C.near) g.traverse((m) => near.add(m));
    try { E.scene.traverse((m) => { if (!m.isMesh) return; const cast = m.castShadow || near.has(m), k = (Array.isArray(m.material) ? m.material : [m.material]).map((x) => x && x.uuid).join() + (m.isInstancedMesh ? 'i' : '') + (m.isSkinnedMesh ? 's' : '') + (m.morphTargetInfluences ? 'm' : '') + (cast ? 'c' : ''); if (seen.has(k)) return; seen.add(k);
        keepT.push([m, m.visible, m.castShadow, m.frustumCulled]); if (cast) m.castShadow = true; m.frustumCulled = false; for (let q = m; q; q = q.parent) { if (!q.visible) { keepT.push([q, false, q.castShadow, q.frustumCulled]); q.visible = true; } } });
      for (const lv of warmLevels()) atLevel(lv, () => { E.renderer.shadowMap.needsUpdate = true; E.POSTFX.draw(E.scene, E.camera, E.focus); }); }   /* (and everything hidden in the lobby, once per material, at every level) */
    catch (e) { console.warn('warm shadows', e); }
    finally { for (let i = keepT.length - 1; i >= 0; i--) { const [o, v, c, f] = keepT[i]; o.visible = v; o.castShadow = c; o.frustumCulled = f; } } }
  if (PH.phase === 'grid' && L.length) { const keep = [], keepV = [];
    try { for (const r of L) { const m = r.R; if (!m) continue; keep.push([m, m.root.visible, !!m.isLite, !!m.lodFar]); m.root.visible = true; m.sc.traverse((o) => { if (o.isMesh) { o.userData.fc0 = o.frustumCulled; o.userData.cs0 = o.castShadow; o.frustumCulled = false; if (o.isSkinnedMesh) for (let q = o; q && q !== m.root; q = q.parent) if (!q.visible) { keepV.push(q); q.visible = true; } } }); }   /* (the body and everything above it shown: hidden in the lobby, its shaders were first built mid-race) */
      for (const lite of [true, false]) for (const far of [true, false]) { for (const [m] of keep) { if (m.setLite) m.setLite(lite); m.setFar(far); m.sc.traverse((o) => { if (o.isMesh) o.castShadow = !!o.isSkinnedMesh; }); } for (const lv of warmLevels()) atLevel(lv, () => { E.renderer.shadowMap.needsUpdate = true; E.POSTFX.draw(E.scene, E.camera, E.focus); }); }   /* (the followed rider's body casts in the race: its depth shader too) */
      // three's shared shadow material only picks a new shader when the caster before it differs (skinned or not), so with every body casting only the
      // first one's kind (its picture, its sides) was built: one shadow pass per kind of body, that rider alone casting, in full look as in the race
      const seenB = new Set(); for (const [m] of keep) { if (m.setLite) m.setLite(false); m.setFar(false); }
      for (const [m] of keep) { const bodies = []; m.sc.traverse((o) => { if (o.isSkinnedMesh) bodies.push(o); }); const kb = bodies.map((o) => (Array.isArray(o.material) ? o.material : [o.material]).map((x) => x && `${x.side}${x.map ? 'm' : ''}${x.alphaTest > 0 ? 'a' : ''}`).join()).join('|');
        if (!bodies.length || seenB.has(kb)) continue; seenB.add(kb);
        for (const [m2] of keep) m2.sc.traverse((o) => { if (o.isMesh) o.castShadow = m2 === m && !!o.isSkinnedMesh; });
        E.renderer.shadowMap.needsUpdate = true; E.POSTFX.draw(E.scene, E.camera, E.focus); }
    } catch (e) { console.warn('warm riders', e); }
    finally { for (const q of keepV) q.visible = false; for (const [m, vis, lite, far] of keep) { m.root.visible = vis; if (m.setLite) m.setLite(lite); m.setFar(far); m.sc.traverse((o) => { if (o.isMesh && o.userData.fc0 != null) { o.frustumCulled = o.userData.fc0; o.castShadow = o.userData.cs0; delete o.userData.fc0; delete o.userData.cs0; } }); } } }
  if (PH.phase === 'grid' && L.length) { try { E.renderer.shadowMap.needsUpdate = true; E.POSTFX.draw(E.scene, E.camera, E.focus); } catch (e) { /* the next frame draws it */ } }   /* (the last picture drawn is the real one: no warm-up frame reaches the screen) */
  warmOK = true; reportModels();
}
function regrid() { let i = 0; for (const r of [...R.values()].sort((a, b) => a.idx - b.idx)) { r.grid = i++; r.homeI = r.grid % 4; r.st.slot = SLOTS[r.homeI]; r.st.li = r.homeI; r.st.keepSlot = true; } }   /* (each rider's own lane for the race) */
const gridOff = (r) => -2.8 * Math.floor((r.grid || 0) / 4);

function netState(id, f) {
  const r = R.get(id); if (!r) return; let t = now();
  if (typeof f.s !== 'number' || !isFinite(f.s)) return;   // (the phone's last word, {done, score}, carries no trail position)
  // when was this true? tp = the phone's clock; the smallest (arrival − tp) seen is its clock offset plus the quickest trip (it may creep up
  // 2 ms a second if the network gets slower for good), so a message that waited in a queue on a bad Wi-Fi counts as old, not new
  if (typeof f.tp === 'number') { if (r.lastTp && f.tp <= r.lastTp && f.tp > r.lastTp - 60000) return; if (r.lastTp && f.tp < r.lastTp - 60000) r.off = null;   /* (a clock set back: start the offset again) */ r.lastTp = f.tp;
    const wall = Date.now(), o = wall - f.tp; r.off = r.off == null ? o : Math.min(o, r.off + (wall - (r.offW || wall)) * 0.002); r.offW = wall; t -= Math.max(0, o - r.off); }
  r.lost = 0;
  if (f.asked != null && f.asked > r.asked) { r.ev = { k: (f.right || 0) > r.right ? 'good' : 'bad', t, clip: '' }; }
  else if (f.right != null && f.right > r.right) r.ev = { k: 'good', t, clip: '' };   /* (the right word came after the question showed: the jump's trick) */
  if (r.net && r.net.jq && !f.jq && !f.crash && f.clip === 'bush_land') r.ev = { k: 'bad', t, clip: 'bush_land' };   /* (a wrong word in the slow trick: he bails) */
  if (f.clip && r.ev && t - r.ev.t < 1500 && !r.ev.clip && /trick_|bush_land|wobble/.test(f.clip)) r.ev.clip = f.clip;
  if (f.fin && !r.fin && PH.phase === 'race') { r.fin = true; r.finW = t; r.finT = f.finT || 0; r.ev = { k: 'fin', t, clip: '' }; }
  r.asked = f.asked ?? r.asked; r.right = f.right ?? r.right; r.streak = f.streak ?? r.streak; r.pts = f.pts ?? r.pts;
  if (f.kind && f.kind !== 'main' && (!r.net || r.net.kind !== f.kind)) r.ev = { k: 'path', t, clip: '', path: f.kind };   /* (a wrong path's obstacle: the mud, the rocky hill, the tunnel) */
  // (2026-12-06) a jump's question on the phone: the slow-motion trick (jq), and a fall when the time ran out (crash)
  if (f.jq && !(r.net && r.net.jq)) r.ev = { k: 'trickq', t, clip: f.clip || '' };
  if (f.crash && !(r.net && r.net.crash)) r.ev = { k: 'crash', t, clip: 'bush_land' };
  // (2026-12-06 night) the forks' boosts and slow-downs, and a fallen rider getting back on the bike
  if ((f.bo || 0) > ((r.net && r.net.bo) || 0)) r.ev = { k: 'boost', t, clip: '', n: f.bo };
  if (f.sl && !(r.net && r.net.sl)) r.ev = { k: 'slow', t, clip: '' };
  if (f.up && !(r.net && r.net.up)) r.ev = { k: 'up', t, clip: '' };
  r.net = f; r.at = t; if (r.gone) r.gone = false;
  // (2026-12-06) the rider's timeline for the smooth board (riderTick, sample): when it was true, where, how fast along the trail and up (a jump
  // question's slow motion counted in), the rest of the state for the clips and flags at that moment
  const B = r.buf || (r.buf = []), arr = now(); let T = t; if (B.length && T <= B[B.length - 1].T) T = B[B.length - 1].T + 1;
  // (2026-12-06 night, Michal: "make every slow motion smooth, even on the teacher's screen") every state's speeds are counted in the phone's own
  // slow motion (ts: a fork's question rides on slowly, a jump's trick hangs), not only a jump's: the old rule took a fork's question for a stop,
  // so the guess between two states said "standing" while the rider rolled on, and every state then pulled him on with a step. Only a real
  // hold (fz: the big drop's freeze) stands still. ct: where his one-shot clip was (the trick, the fall), so the board plays the same moment of
  // it in between the states too; roll: a fall's tilt, so the bike lies down and comes back up smoothly
  const ts = X.cl(f.ts ?? 1, 0.01, 1), stop = !!f.fz || (f.fin && (f.vv || 0) < 0.3);
  // (2026-12-07, Michal: "not entirely dependent on the school's wifi") how fast this rider has been going over the last few seconds (the guess
  // for a long silence: the phone rides on without the Wi-Fi), and when the phone itself put him back (a fall's restart: the one real step back)
  { const p = B[B.length - 1]; if (p && T > p.T) { const dts = (T - p.T) / 1000, vi = (f.s - p.s) / dts; if (f.s < p.s - 4) r.backT = arr; else if (vi >= 0 && vi <= VMAX) r.vAvg = r.vAvg == null ? vi : r.vAvg + (vi - r.vAvg) * (1 - Math.exp(-dts / 6)); r.vAvgN = (r.vAvgN || 0) + 1; } }
  B.push({ T, s: f.s, v: stop ? 0 : (f.vv || 0) * ts, y: f.y ?? 0, vy: stop ? 0 : (f.vy || 0) * ts, g: 9.8 * ts * ts, f, ct: typeof f.ct === 'number' && X.ONCE.has(f.clip) ? f.ct : null, roll: f.crash && typeof f.roll === 'number' ? f.roll : null }); while (B.length > 3 && B[1].T < arr - 4000) B.shift();
  // how far apart the states come and how late (past the quickest trip seen): the board's delay for this rider follows them
  if (r.lastT != null) { const gap = X.cl(T - r.lastT, 0, 2000); r.gapE = r.gapE == null ? gap : r.gapE + (gap - r.gapE) * 0.08; } r.lastT = T;
  const late = Math.max(0, arr - T); r.lateE = r.lateE == null ? late : r.lateE + (late - r.lateE) * 0.08; r.lateD = r.lateD == null ? 0 : r.lateD + (Math.abs(late - r.lateE) - r.lateD) * 0.08;
}

// (2026-12-06, Michal: "make the teacher's app broadcast view smooth: use interpolation and prediction for player positions so movement looks fluid
// even on imperfect connections") the board no longer chases each phone's newest word. Every state goes into the rider's own short timeline at
// the time it was true on the phone (netState), and the board draws each rider a little in the past (r.dlyC: about one state's gap plus how late
// they have been coming, 0.16-0.7 s, so there is nearly always a state on both sides). Between two states: a cubic through both positions with
// the speeds there (worked out from the positions on both sides: no corners, no steps, no overshoot). Past the last one (a stall): on at its speed, a flight on its arc, at most 1.5 s (the prediction). When the
// late states then show the guess was off, the difference melts away over about 0.3 s (a correction speed that itself changes gently) instead of a jump, and the rider never moves backwards.
// the speed along the trail at state j, from the positions round it (the phone's own speed figure is not always how fast its place on the trail
// moves: the rollers, the trick's end); never negative, never more than 3x the slower side (a curve that cannot overshoot: Fritsch-Carlson)
const VMAX = 30;   /* (2026-12-07, Michal: "the players are jumping ... bugging": two states a millisecond apart (the phone's first word at GO) made a speed of hundreds of m/s: the rider shot 50 m down the start and snapped back. No bike goes faster than this) */
function tanAt(B, j) { const v = tanAt0(B, j); return Math.min(VMAX, v); }
function tanAt0(B, j) {
  const p = B[j - 1], c = B[j], n = B[j + 1], dP = p && c.T - p.T >= 40 ? (c.s - p.s) / ((c.T - p.T) / 1000) : null, dN = n && n.T - c.T >= 40 ? (n.s - c.s) / ((n.T - c.T) / 1000) : null;
  if (c.v === 0 && !n) return 0;   /* (the newest state says it stopped: a question) */
  if (dP == null && dN == null) return c.v; if (dP == null) return Math.max(0, dN); if (dN == null) return dP < -1 ? c.v : Math.max(0, dP);
  if (dP <= 0 || dN <= 0) return 0; return Math.min((dP + dN) / 2, 3 * Math.min(dP, dN));
}
function sample(r, T) {
  const B = r.buf; let i = B.length - 1; while (i > 0 && B[i].T > T) i--;
  const a = B[i], b = B[i + 1], o = { f: a.f, s: a.s, v: a.v, y: a.y, vy: a.vy, ct: a.ct, roll: a.roll };
  if (T <= a.T) return o;
  if (b && b.T > a.T) { const u = (T - a.T) / (b.T - a.T); if (a.ct != null && b.ct != null && a.f.clip === b.f.clip && b.ct >= a.ct) o.ct = a.ct + (b.ct - a.ct) * u; if (a.roll != null && b.roll != null) o.roll = a.roll + (b.roll - a.roll) * u; }
  else if (a.ct != null) { const p = B[i - 1]; if (p && p.ct != null && p.f.clip === a.f.clip && a.T > p.T) o.ct = a.ct + Math.max(0, (a.ct - p.ct) / ((a.T - p.T) / 1000)) * Math.min(1.5, (T - a.T) / 1000); }   /* (past the newest state: on at the clip's last pace) */
  if (b) {
    if (b.s - a.s < -4) return o;   /* (a jump back: a fall's restart before the jump; held where it was until its time comes, then placed) */
    const h = (b.T - a.T) / 1000, u = (T - a.T) / (b.T - a.T), u2 = u * u, u3 = u2 * u, H = (p0, v0, p1, v1) => (2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * h * v0 + (3 * u2 - 2 * u3) * p1 + (u3 - u2) * h * v1,
      D = (p0, v0, p1, v1) => ((6 * u2 - 6 * u) * p0 + (3 * u2 - 4 * u + 1) * h * v0 + (6 * u - 6 * u2) * p1 + (3 * u2 - 2 * u) * h * v1) / h;
    const ma = tanAt(B, i), mb = tanAt(B, i + 1);
    o.s = X.cl(H(a.s, ma, b.s, mb), Math.min(a.s, b.s), Math.max(a.s, b.s)); o.v = X.cl(D(a.s, ma, b.s, mb), 0, VMAX); o.kick = Math.abs(b.v - a.v) / h > 12;   /* (tests: the phone itself changed speed hard here: a question's stop, an answer's boost, a slow-motion trick) */
    if (a.f.air && b.f.air) { o.y = H(a.y, a.vy, b.y, b.vy); o.vy = D(a.y, a.vy, b.y, b.vy); }
    else if (a.f.air) { const dt = (T - a.T) / 1000; o.y = a.y + a.vy * dt - 0.5 * a.g * dt * dt; o.vy = a.vy - a.g * dt; }
    else if (b.f.air && r.st) {   /* (2026-12-06 night) a takeoff between two states: the phone flew off the lip a few metres before its next state said so; the
      board rode on, dropped off the kicker's end and then jumped up to the flight. Now the flight is traced back from that state to where it meets the
      ramp, and the rider leaves the ground right there, on a curve that ends exactly in the phone's flight */
      const hs = (w) => { const w2 = w * w, w3 = w2 * w; return (2 * w3 - 3 * w2 + 1) * a.s + (w3 - 2 * w2 + w) * h * ma + (3 * w2 - 2 * w3) * b.s + (w3 - w2) * h * mb; };
      let uT = 0; for (let w = 0.95; w >= 0; w -= 0.05) { const dt = (w - 1) * h, yb = b.y + b.vy * dt - 0.5 * b.g * dt * dt; if (yb <= M.rideYFor(r.st, hs(w))) { uT = w + 0.05; break; } }
      if (u >= uT) { const y0 = M.rideYFor(r.st, hs(uT)), h2 = Math.max(0.01, (1 - uT) * h), w = (u - uT) / (1 - uT || 1), w2 = w * w, w3 = w2 * w, v0 = (b.y - y0) / h2 + 0.5 * b.g * h2;
        o.y = (2 * w3 - 3 * w2 + 1) * y0 + (w3 - 2 * w2 + w) * h2 * v0 + (3 * w2 - 2 * w3) * b.y + (w3 - w2) * h2 * b.vy; o.vy = ((6 * w2 - 6 * w) * y0 + (3 * w2 - 4 * w + 1) * h2 * v0 + (6 * w - 6 * w2) * b.y + (3 * w2 - 2 * w) * h2 * b.vy) / h2; o.air = true; } }
    return o;
  }
  const dt = Math.min(1.5, (T - a.T) / 1000), pv = tanAt(B, i); o.s = a.s + pv * dt; o.v = pv; o.pred = dt;
  // (2026-12-07, Michal: "not entirely dependent on the school's wifi") a long silence (the phone's Wi-Fi, or the teacher's): no more holding at
  // 1.5 s (the rider rocked to and fro there, then jumped 100 m when the states came back). The phone rides on without the Wi-Fi, so the board does
  // too: from the last pace towards the class's pace now (the riders still heard; or his own of the last seconds when nobody is), a step at a time
  // (so a changing pace never moves the guess back), a little under it (catching up later looks better than waiting), for up to 60 s, then
  // slowing to a stop; a held state (the big drop's wait) holds 4 s first. Never past the finish (only the phone says he finished)
  const dAll = (T - a.T) / 1000;
  if (dAll > 1.5 && !a.f.fin) {
    if (r.gA !== a.T || r.gT == null || T < r.gT) { r.gA = a.T; r.gT = a.T + 1500; r.gS = a.s + pv * 1.5; r.gV = pv; }
    const dg = (T - r.gT) / 1000;
    if (dg > 0) { const hold = a.v === 0 && a.f.fz && dAll < 4, vt = hold || dAll > 60 ? 0 : 0.9 * X.cl(PH.vMedS != null && r.vAvg != null && r.vAvgN > 40 ? (PH.vMedS + r.vAvg) / 2 : PH.vMedS ?? r.vAvg ?? pv, 0, VMAX);   /* (half the class's pace, half his own once he has ridden a while: a slower rider stays slower) */
      r.gV += (vt - r.gV) * (1 - Math.exp(-dg / (dAll > 60 ? 2.5 : 1.2))); r.gS += r.gV * dg; r.gT = T; }
    const sMax = Math.max(a.s, X.FIN - 1); o.s = Math.min(r.gS, sMax); o.v = o.s >= sMax ? 0 : r.gV; o.pred = dAll; }
  if (a.f.air) { o.y = a.y + a.vy * dt - 0.5 * a.g * dt * dt; o.vy = a.vy - a.g * dt; }
  return o;
}
function riderTick(r, rdt, t) {
  const st = r.st, R2 = r.R; let f = r.net;
  if (PH.phase === 'grid' || !f || !r.buf || !r.buf.length) { st.s = -14 + gridOff(r); st.v = 0; st.air = false; st.lane = 1; if (R2 && R2.cur !== 'idle_start') R2.play('idle_start', 0.3); }
  else if (PH.phase === 'race' || PH.phase === 'podium') {
    const want = X.cl((r.gapE ?? 250) + (r.lateE ?? 0) + 1.5 * (r.lateD ?? 0) + 30, 160, 700);
    r.dlyC = r.dlyC == null ? want : r.dlyC + X.cl(want - r.dlyC, -80 * rdt, 160 * rdt);   /* (the delay changes slowly: the board's clock for this rider runs at most 8% fast or 16% slow) */
    const k = sample(r, t - r.dlyC); f = k.f;
    const raw = k.s + gridOff(r) * (1 - X.sstep(-14, 8, k.s));
    const gapS = raw - st.s, backOK = r.backT && now() - r.backT < 4000;
    if (r.resync || !r.smOn || gapS > 220 || gapS < -150 || (gapS < -8 && backOK)) { st.s = raw; r.cv = 0; r.resync = false; r.smOn = true; r.snapF = true; if (shot && shot.id === r.id && PH.phase === 'race') shot = null; }   /* (far off: a reconnect, the tab coming back, a restart before the jump: placed there, the camera cuts away) */
    else { const far = gapS > 6, capV = far ? Math.min(28, 2 + 0.5 * k.v + (gapS - 6) / 2.5) : 2 + 0.5 * k.v, capN = gapS < -3 ? 0.65 * k.v + 2 : capV, cvT = X.cl(gapS / (far ? 1.2 : 0.3), -capN, capV); r.cv = (r.cv || 0) + X.cl(cvT - (r.cv || 0), -20 * rdt, 20 * rdt); st.s += X.cl(k.v + r.cv, 0, far ? VMAX + 30 : VMAX + 4) * rdt; }   /* (2026-12-07: a rider far behind his states (the Wi-Fi came back) catches up riding fast for a few seconds, no jump; one ahead of them eases off to a third of his speed, never rolls back; only a jump of 220 m, or a real restart from the phone, places him) */   /* (the board's own speed: the rider's, plus a correction that closes the gap to the curve in ~0.3 s, at most 2 m/s + half the speed, itself changing gently) */
    st.v = k.v; st.lane = f.lane ?? 1; r.pred = k.pred || 0; if (k.kick) r.kickT = t;
    // the jump question's slow-motion trick (jq) is in the timeline too: its states carry the slow speeds, so the flight goes on slowly
    if (f.air || k.air) { if (!st.air) { st.air = true; st.y = st.yd != null && Math.abs(st.yd - k.y) < 3 ? st.yd : k.y; r.airT = t; } st.y += (k.y - st.y) * (1 - Math.exp(-(t - (r.airT || 0) < 500 ? 8 : 25) * rdt)); st.vy = k.vy; }   /* (from where the rider was drawn, easing into the phone's flight) */
    else st.air = false;
    if (st.air) { const gy = M.rideYFor(st, st.s); if (st.y < gy) st.y = gy; }   /* (a guessed flight never dips under the trail) */
    st.fin = !!f.fin; st.wob = f.clip === 'wobble' || (f.clip === 'bush_land' && !f.crash) ? 1 : Math.max(0, st.wob - rdt);
    st.roll = k.roll != null ? k.roll : null;   /* (a fall: the bike on its side, as on the phone, tipping over and back up smoothly) */
    if (R2 && f.clip && f.clip !== R2.cur && R2.acts[f.clip]) R2.play(f.clip, f.clip === 'ready' || f.clip === 'pedal' ? 0.3 : 0.15, f.clip === 'pedal' ? X.cl((st.v / R2.wr) / (2 * Math.PI) / 2.4 * 0.8, 0.3, 2.2) : 1);
    // a one-shot clip (the slow trick, the fall) at the very moment the phone was showing it: its time comes from the timeline, in between
    // the states too, so a 1% slow motion is as smooth as full speed and never runs ahead or waits (cts, the clip's rate, only when ct is missing)
    if (R2 && k.ct != null && f.clip && R2.cur === f.clip && R2.acts[f.clip]) { const a = R2.acts[f.clip]; a.time = Math.min(a.getClip().duration, Math.max(0, k.ct)); a.timeScale = 0; }
    else if (R2 && typeof f.cts === 'number' && f.clip && R2.cur === f.clip && /^trick_/.test(f.clip) && R2.acts[f.clip]) R2.acts[f.clip].timeScale = X.cl(f.cts, 0.005, 4);
    // the wheels: rolling at his speed on the ground, coasting down in the air, braking to a stop when he falls or stands (2026-12-06 night:
    // "the wheels are still spinning on the teacher's app")
    { const w0 = r.wv || 0, wt = st.roll != null || f.crash ? 0 : st.air ? w0 * 0.9 : st.v; r.wv = w0 + (wt - w0) * (1 - Math.exp(-(f.crash ? 2.2 : st.air ? 0.5 : 8) * rdt)); if (r.wv < 0.02) r.wv = 0; }
    // the F1 gaps: when each 4 m mark of the trail was passed
    const mi = Math.floor((r.net.s + 14) / MARK); while (r.passI <= mi && r.passI < 400) r.pass[r.passI++] = t;
  }
}
// ---------- lanes: everyone in their own lane, never through each other ----------
// (2026-12-06, Michal: "players must stay in their assigned lanes without lagging between lanes, and must not overlap or pass into each other")
// Each rider rides their own lane across the trail (the start grid's slot, SLOTS[grid % 4]) for the whole race; the old soft step sideways
// (a slow drift that flipped from side to side and let 3 riders overlap) is gone. Only when a rider closes on one in the SAME lane (and the
// same fork path) do they step into the next lane, if it is clearly free ahead and behind; the step is quick (about 0.25 s), they keep it at
// least LANE_HOLD s and go back to their own lane once it is clear. With no free lane they wait behind (never through).
const LANE_GAP = 2.4, LANE_CLEAR = 3.4, LANE_HOLD = 0.5, BODY_W = 0.95;   // (BODY_W: two riders closer than this across the trail touch)
// where a rider is across the trail (metres from the spine) in lane li, at s: the real geometry, so a fork's paths count as apart only once
// they really are apart (no more overlaps where the paths split or meet)
const latOf = (st, li, s = st.s) => M.dFor({ lane: st.lane, slot: SLOTS[li], off: 0, keepSlot: true }, s);
const near = (a, liA, b, liB, s) => Math.abs(latOf(a, liA, s) - latOf(b, liB, s)) < BODY_W;
function laneFree(list, me, li, ahead, behind) {
  const st = me.st;
  for (const o of list) { if (o === me) continue; const os = o.st, d = os.s - st.s; if (d > ahead || -d > behind) continue;
    if (near(st, li, os, os.li ?? 0, st.s)) return false; }
  return true;
}
function passing(list, rdt) {
  const t = now(), sorted = [...list].sort((a, b) => b.st.s - a.st.s || (a.idx ?? 0) - (b.idx ?? 0));
  for (const r of sorted) {
    const st = r.st, home = r.homeI ?? 0; if (st.li == null) st.li = home;
    const since = t - (st.liT || 0);
    if (PH.phase !== 'race') { st.li = home; }
    else if (since > LANE_HOLD * 1000) {
      // the rider ahead of me, in my way (closer than LANE_GAP along the trail and touching across it)
      let block = null; for (const o of list) { if (o === r) continue; const d = o.st.s - st.s; if (d > 0 && d < LANE_GAP && near(st, st.li, o.st, o.st.li ?? 0, st.s) && (!block || d < block.st.s - st.s)) block = o; }
      if (st.li !== home && !block && laneFree(list, r, home, LANE_CLEAR, LANE_GAP)) { st.li = home; st.liT = t; }   // (back to my own lane)
      else if (block) {   // step into a free neighbouring lane (towards my own first); never two lanes at once
        const dir = home > st.li ? 1 : home < st.li ? -1 : (st.li < 2 ? 1 : -1), tries = [st.li + dir, st.li - dir].filter((x) => x >= 0 && x < SLOTS.length);
        const to = tries.find((x) => laneFree(list, r, x, LANE_CLEAR, LANE_CLEAR));
        if (to != null) { st.li = to; st.liT = t; }
      }
    }
    // the lane across the trail: quick and crisp, no drift
    const want = SLOTS[st.li]; st.slot = st.slot == null ? want : st.slot + (want - st.slot) * (1 - Math.exp(-14 * rdt)); if (Math.abs(want - st.slot) < 0.004) st.slot = want;
    r.offT = 0;
  }
  // never through: anyone just ahead and touching across the trail (in my lane, or where I am right now) = wait behind. Front to back, and again
  // until nothing moves (2026-12-06: in one pass, two riders waiting behind the same rider were both put on the same spot, inside each other)
  for (let k = 0; k < 4; k++) {
    let moved = false; const ord = [...list].sort((a, b) => b.st.s - a.st.s || (a.idx ?? 0) - (b.idx ?? 0));
    for (let i = 1; i < ord.length; i++) { const st = ord[i].st;
      for (let j = 0; j < i; j++) { const o = ord[j]; if (o.onPodium) continue; const d = o.st.s - st.s;
        if (d >= 0 && d < LANE_GAP * 0.85 - 1e-6 && (near(st, st.li, o.st, o.st.li ?? 0, st.s) || Math.abs(M.dFor(st, st.s) - M.dFor(o.st, o.st.s)) < BODY_W)) {
          // (2026-12-07, Michal: "the players are ... bugging in the lanes": this used to put him straight back behind the rider ahead, up to 3 m in one
          // frame. Now he is held where he was drawn last frame (at most 2 m/s back, as if braking hard): never a step back)
          const floor = ord[i].snapF || ord[i].s0 == null ? -1e9 : ord[i].s0, ns = Math.max(o.st.s - LANE_GAP * 0.85, floor);   /* (held back at most to where he was drawn last frame: never a step backwards) */
          if (ns < st.s - 1e-6) { st.s = ns; moved = true; ord[i].clampF = true; } } } }
    if (!moved) break;
  }
  // whoever is still touching another (held, or two fork paths meeting) leans out sideways a little, smoothly, instead of riding inside him
  for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) { const a = list[i], b = list[j]; if (Math.abs(a.st.s - b.st.s) > LANE_GAP * 0.85) continue;
    const da = M.dFor({ ...a.st, off: 0 }, a.st.s), db = M.dFor({ ...b.st, off: 0 }, b.st.s), gap = Math.abs(da - db); if (gap >= BODY_W) continue;
    const push = (BODY_W - gap) / 2, sg = da < db || (da === db && (a.idx ?? 0) < (b.idx ?? 0)) ? -1 : 1, w = 1 - Math.abs(a.st.s - b.st.s) / (LANE_GAP * 0.85); a.offT += sg * push * w; b.offT -= sg * push * w; }
  for (const r of list) { const st = r.st, tgt = X.cl(r.offT || 0, -0.7, 0.7); st.off = (st.off || 0) + (tgt - (st.off || 0)) * (1 - Math.exp(-6 * rdt)); if (Math.abs(st.off) < 0.002 && !tgt) st.off = 0; }
}

// ---------- the race ----------
function go() {
  if (PH.phase !== 'grid') return; PH.phase = 'count'; E.banner('3', '', 700);
  setTimeout(() => E.banner('2', '', 700), 800); setTimeout(() => E.banner('1', '', 700), 1600);
  setTimeout(() => { E.banner('GO!', '', 1000); PH.phase = 'race'; PH.goW = now(); shot = null; for (const r of R.values()) { r.passI = 0; r.pass = []; } }, 2400);
}
function order() {
  const L = [...R.values()];
  return L.sort((a, b) => (a.gone !== b.gone ? (a.gone ? 1 : -1) : a.fin && b.fin ? a.finW - b.finW : a.fin ? -1 : b.fin ? 1 : (b.net ? b.net.s : -99) - (a.net ? a.net.s : -99) || a.idx - b.idx));
}
function results() {
  return order().map((r, i) => ({ id: r.id, name: r.name, rider: r.rider, helm: r.helm | 0, place: i + 1, time: r.fin ? (r.finW - PH.goW) / 1000 : null, right: r.right, asked: r.asked, pts: r.pts, gone: r.gone }));
}
function endRace() {
  if (PH.phase === 'podium' || PH.phase === 'results' || PH.phase === 'grid') return;
  PH.phase = 'podium'; PH.endW = now(); const res = results(), pod = S.pod;
  // (2026-12-03) the 3D podium scene (podium-mtb.js): the top three on the log podium as 3D riders, everyone else behind them with their boards
  const list = res.map((o) => { const r = R.get(o.id); return { name: o.name, rider: o.rider, helm: o.helm, score: `${o.pts} pts`, sub: o.time != null ? fmt(o.time) : o.gone ? 'out' : '', R: r && r.R ? r.R : null, id: o.id }; }).filter((e) => e.R);
  for (const r of R.values()) r.onPodium = false; list.slice(0, list.length <= 4 ? 4 : 3).forEach((e) => { R.get(e.id).onPodium = true; });
  setLower(null, ''); ui.el.classList.add('pod');
  pod.show(E, list).then(() => { if (list[0]) E.banner(`${list[0].name} WINS!`, 'the class race', 3000); }).catch((e) => console.warn('podium', e));
  setTimeout(showResults, 6500);
}
function showResults() { if (PH.phase !== 'podium') return; PH.phase = 'results'; post({ cast: 'done', list: results() }); }   // (the phones show the same podium)
function again() {
  if (S.pod) S.pod.hide(); ui.el.classList.remove('pod'); PH.phase = 'grid'; PH.doneSent = false; shot = null;
  for (const r of R.values()) { Object.assign(r, { wv: 0, net: null, buf: null, smOn: false, lastT: null, dlyC: null, fin: false, finW: 0, right: 0, asked: 0, streak: 0, pts: 0, ev: null, pass: [], passI: 0, onPodium: false, place: 0 }); r.st.off = 0; r.st.li = r.homeI ?? null; r.st.liT = 0; }
  if (fake) fake.reset();
  for (const r of [...R.values()]) if (r.gone) removeRider(r);
}
const fmt = (sec) => { const m = Math.floor(sec / 60), s = sec - m * 60; return m ? `${m}:${s.toFixed(1).padStart(4, '0')}` : `${s.toFixed(1)} s`; };

// ---------- each frame ----------
function update(e, dt, rdt) {
  const t = now(), list = [...R.values()].filter((r) => r.R);
  if (PH.frameT && t - PH.frameT > 1000) { for (const r of R.values()) r.resync = true; shot = null; }   // (back from a hidden tab: a camera cut, everyone where their phone is)
  PH.frameT = t;
  if (fake) fake.tick(rdt);
  { const vs = list.filter((r) => r.st && !r.fin && r.at && t - r.at < 2500 && PH.phase === 'race').map((r) => r.st.v || 0).sort((a, b) => a - b); PH.vMed = vs.length ? vs[vs.length >> 1] : null; PH.vMedS = PH.vMed == null ? null : PH.vMedS == null ? PH.vMed : PH.vMedS + (PH.vMed - PH.vMedS) * (1 - Math.exp(-rdt / 3)); }   /* (the class's pace now: the guess for a rider whose phone went quiet) */
  for (const r of list) { r.s0 = r.st.s; if (!r.onPodium) riderTick(r, rdt, t); }   /* (s0: where he was drawn last frame: the "never through" rule below may hold him there, never pull him back) */
  passing(list.filter((r) => !r.onPodium && !r.gone), rdt);
  for (const r of list) if (!r.onPodium) M.placeRacer({ st: r.st, R: r.R, friend: true, spinV: PH.phase === 'race' ? r.wv || 0 : 0, dt: rdt });
  smoothTick(list.filter((r) => !r.onPodium), rdt);
  // the focus: the mood (light, haze) and the shadows follow the rider on camera
  const fr = shot && R.get(shot.id); S.s = fr ? fr.st.s : -14;
  director(t, rdt);
  // what is drawn: EVERY rider (2026-12-03, Michal: "it shows only 5"): the few nearest the camera (and the one on camera) as the full models, all
  // the others as their light versions (about a tenth of the triangles, the same clips); only the one on camera casts a shadow
  const cp = E.camera.position; for (const r of list) r.cd = r.R.root.position.distanceTo(cp);
  // (the triangle guard: a heavy frame draws one rider fewer in 3D until it is back under; max 100k per frame)
  if (PH.full == null) PH.full = 2; if (PH.phase === 'grid' || PH.phase === 'count') PH.full = Math.min(PH.full, 2);   /* (the grid: the whole field stands in one picture) */
  PH.gT = (PH.gT || 0) - rdt; if (E.tris > 92000 && PH.full > 1) { PH.full = 1; PH.gT = 1.2; }   /* (a heavy frame: at once only the rider on camera stays a full model) */
  else if (PH.gT <= 0) { PH.gT = 0.4; PH.full = E.tris > 88000 ? Math.max(1, PH.full - 1) : E.tris < 72000 ? Math.min(MAXFULL, PH.full + 1) : PH.full; }
  const near = list.filter((r) => !r.gone || r.onPodium).sort((a, b) => a.cd - b.cd); let n = 0;
  PH.fN = (PH.fN || 0) + 1;
  for (const r of near) { const full = r.onPodium || ((n < (PH.full || MAXFULL) || r === fr) && r.cd < 130 && r.cd > 2.2); if (full && !r.onPodium) n++; const seen = full || (r.cd < 190 && r.cd > 2.2 && !r.gone);
    r.R.root.visible = seen; if (r.R.setLite) r.R.setLite(!full); r.R.setFar(r.cd > 12 || !full);
    if (seen && !full) { r.mdt = (r.mdt || 0) + rdt; if ((PH.fN + r.idx) % 2 === 0) { r.R.mixer.update(r.mdt); r.mdt = 0; } }   /* (the light riders' clips at half the rate) */
    const c = full && r === fr && r.cd < 25; if (r.cast !== c) { r.cast = c; r.R.sc.traverse((o) => { if (o.isMesh) o.castShadow = c && o.isSkinnedMesh; }); }
    if (full) r.R.mixer.update(rdt); }
  for (const r of list) if (r.gone && !r.onPodium) r.R.root.visible = false;
  if (PH.phase === 'podium' || PH.phase === 'results') { for (const r of list) if (!r.onPodium) r.R.root.visible = false; if (S.pod) S.pod.update(E, rdt); }
  X.zoneMood(E, rdt); X.sndTick(E, dt, rdt); S.dust && S.dust.update(rdt); M.lod(E); X.lifeTick(E, S.uT.value, rdt);
  tags(list, fr); towerTick(t, rdt); mapTick(fr); lowerTick(t);
  // the standings for the phones, once a second; everyone home: the podium
  standT -= rdt; if (standT <= 0) { standT = 1; standings(); }
  finishCheck(rdt);
}
function standings() { if (PH.phase !== 'race' && PH.phase !== 'podium') return; const L = order(); post({ cast: 'pos', list: L.map((r, i) => [r.id, i + 1, +X.cl(((r.net ? r.net.s : -14) + 14) / (X.FIN + 14), 0, 1).toFixed(3), r.net && r.net.lane != null ? r.net.lane : 1, r.rider, r.idx]), n: L.filter((r) => !r.gone).length }); }   /* (each rider's place and how far along: the phones' place pill and minimap) */
function finishCheck(dt) {
  if (PH.phase !== 'race') return; const t = now();
  for (const r of R.values()) if (r.lost && !r.gone && t - r.lost > 120000) { r.gone = true; r.lost = 0; }   // (2 minutes without the phone: OUT)
  const live = [...R.values()].filter((r) => !r.gone); if (live.length && live.every((r) => r.fin)) { PH.allT = (PH.allT || 0) + dt; if (PH.allT > 4) endRace(); } else PH.allT = 0;
}

// ---------- the director ----------
function hotScore(r, t, cur) {
  if (r.gone || !r.R || !r.net) return -1e9; let sc = Math.random() * 0.8; const st = r.st, f = r.net;
  if (r.ev && t - r.ev.t < 2600) sc += r.ev.k === 'bad' || r.ev.k === 'path' ? 7 : r.ev.k === 'fin' ? 8 : r.ev.clip && r.ev.clip.startsWith('trick') ? 6 : 3;
  if (X.JUMPS.some((j) => j + 5 - st.s > 5 && j + 5 - st.s < 28) && !f.ask) sc += 4 + ((r.streak || 0) >= 2 ? 3 : 0);   /* (a rider on a streak heading for a jump: a big trick is coming) */
  if (r.ev && t - r.ev.t < 2600 && (r.ev.k === 'boost' || r.ev.k === 'slow' || r.ev.k === 'up')) sc += r.ev.k === 'up' ? 1 : 3;
  if (r.place === 1) sc += 2; else if (r.place <= 3) sc += 1;
  if (r.arrow.t > t && r.arrow.d > 0) sc += 2.5;
  sc += Math.min(4, (t - r.lastShown) / 7000);
  if (f.jq) sc += 5; else if (f.ask) sc -= 6;   /* (a slow-motion trick waiting for its word is worth watching; a rider stopped at a fork is not) */
  if (f.crash) sc += 4; if (r.fin && !(r.ev && r.ev.k === 'fin' && t - r.ev.t < 4000)) sc -= 7;
  if (r === cur) sc -= 2.5;
  return sc;
}
function director(t, rdt) {
  if (PH.phase === 'grid' || PH.phase === 'count') { PH.camS = null; return gridCam(); }
  // (2026-12-07, Michal: "from the start dont change the view for 10 first seconds so its stable for start") no cuts for the first 10 s after GO:
  // the grid camera just carries on, gliding back down the trail in front of the pack (never a cut, never a new shot to build)
  if (PH.phase === 'race' && t - PH.goW < START_HOLD && !shot) return gridCam(rdt, (t - PH.goW) / 1000);
  if (PH.phase === 'podium' || PH.phase === 'results') return podiumCam();
  const cur = shot && R.get(shot.id);
  if (shot) { shot.t += rdt; if (shot.t > 1.5) FULLMEM[shot.kind] = PH.full; }
  let need = !shot || !cur || !cur.R || cur.gone || shot.t > shot.T;
  if (cur && shot && shot.fixed && cur.st.s > shot.s0 + (shot.kind === 'JUMP CAM' ? 32 : 12)) need = true;
  if (cur && shot && cur.net && cur.net.ask && !cur.net.jq && shot.t > 1.2 && !cur.fin) need = true;   // (a rider reading a question stands still: cut away; not from a slow-motion trick)
  // (2026-12-06 night) a rider in a jump's slow-motion trick keeps the camera until he is down and a moment more (never cut away mid-trick)
  const inTrick = !!(cur && cur.net && !cur.gone && (cur.net.jq || (shot && shot.kind === 'SLOW-MO CAM' && (cur.st.air || cur.net.crash || t - (shot.downT || t) < 1400))));
  if (inTrick) { need = false; shot.T = Math.max(shot.T, shot.t + 0.5); if (!cur.st.air && !shot.downT) shot.downT = t; }
  let best = null, bs = -1e9; for (const r of R.values()) { const s = hotScore(r, t, cur); if (s > bs) { bs = s; best = r; } }
  if (!need && !inTrick && best && best !== cur && bs > 7 && shot.t > (t - PH.goW < START_HOLD + 8000 ? 4 : 1.6) && !shot.ev) need = true;   /* (no quick cuts straight after the start) */
  if (need && best) cutTo(best, t);
  const c2 = shot && R.get(shot.id);
  // (2026-12-06 night, Michal: "when a user has a streak and he's going for a jump ... he's in smooth slow motion ... make it that we know what kind
  // of jump he goes for") the trick a rider is going for is known from the streak before the lip (the phone starts the same one at take-off): the
  // lower third says it on the way in; once the slow-motion trick starts, the camera glides (no cut) into a slow orbit round him for as long as
  // it lasts, with a SLOW-MO tag, so the teacher's screen shows the same smooth slow motion as the phone
  if (c2 && c2.net && shot) {
    const s = c2.st.s, lip = X.JUMPS.findIndex((j) => j + 5 - s > 2 && j + 5 - s < 30);
    if (lip >= 0 && !c2.net.ask && shot.predFor !== lip) { shot.predFor = lip; setLower(c2, `${X.JNAMES[lip]} · GOING FOR ${trickName(c2.streak)}`); }
    if (c2.net.jq && shot.kind !== 'SLOW-MO CAM') { const P = c2.R.root.position, cp = E.camera.position; shot.kind = 'SLOW-MO CAM'; shot.fixed = false; shot.sm0 = t; shot.a0 = Math.atan2(cp.x - P.x, cp.z - P.z); shot.r0 = Math.min(9, Math.max(3.5, Math.hypot(cp.x - P.x, cp.z - P.z))); shot.downT = 0; smClear(shot, P);
      ui.cam.textContent = 'SLOW-MO CAM'; ui.cam.parentNode.classList.remove('flip'); void ui.cam.offsetWidth; ui.cam.parentNode.classList.add('flip'); setLower(c2, `SLOW-MO ${trickName(c2.net.tk ?? c2.streak)} · ANSWERING…`); }
    // a boost or a slow-down on the rider on camera: shown when it happens on the board (the board runs a little behind the phone)
    const ev = c2.ev; if (ev && (ev.k === 'boost' || ev.k === 'slow') && shot.fxFor !== ev && t - ev.t >= (c2.dlyC || 0)) { shot.fxFor = ev; boardFx(ev.k === 'boost' ? 1 : -1); }
  }
  ui.el.classList.toggle('slowmo', !!(shot && shot.kind === 'SLOW-MO CAM'));
  if (shot) shotCam(rdt);
}
const trickName = (streak) => X.TRICKS[Math.min(X.TRICK_CLIPS.length - 1, Math.max(0, streak | 0))];
// the board's own speed lines (a boost) or dim blue edges (a slow-down) for the rider on camera, and the lens widening for a moment
function boardFx(k) { let el = document.getElementById('bcSpeed'); if (!el) { el = document.createElement('div'); el.id = 'bcSpeed'; el.innerHTML = '<i></i><i></i>'; document.body.appendChild(el); }
  el.className = ''; void el.offsetWidth; el.className = k > 0 ? 'go' : 'slow'; PH.fovK = k; }
function cutTo(r, t) {
  const st = r.st, lip = X.JUMPS.find((j) => j + 5 - st.s > 5 && j + 5 - st.s < 28), ev = r.ev && t - r.ev.t < 2600 ? r.ev : null;
  let kind;
  if (ev && ev.k === 'fin') kind = 'FINISH CAM';
  else if (lip != null && Math.random() < 0.7) kind = 'JUMP CAM';
  else if (ev && (ev.k === 'crash' || ev.k === 'up' || (ev.k === 'bad' && ev.clip === 'bush_land'))) kind = 'CRASH CAM';   /* (a fall: wide, from the side, round the rider, clear of the trees) */
  else if (ev && ev.k === 'bad') kind = Math.random() < 0.5 ? 'CHASE CAM' : 'ONBOARD CAM';
  else { const pool = KINDS.filter((k) => k !== lastKind); kind = pool[Math.floor(Math.random() * pool.length)]; }
  if (kind === 'TRACKSIDE CAM' && (X.forkAt(st.s + 6) >= 0 || X.forkAt(st.s + 24 + st.v * 0.8) >= 0)) kind = 'CHASE CAM';   /* (no fixed camera inside a fork: the ridges and the rock tunnel stand in its way) */
  if (PH.phase === 'race' && t - PH.goW < START_HOLD + 1000) kind = 'HELI CAM';   /* (the first shot after the start: wide) */
  // the fixed trackside camera stood wherever the rider was heading, sometimes inside a tree's crown: now the spot (either side, a few metres up or
  // down the trail, nearer or further out) with the most room from the trees round it; with no room anywhere, the chase camera instead
  let TS = null; if (kind === 'TRACKSIDE CAM') { const T = S.treeXY || [], w0 = { x: 0, z: 0 }, sA = st.s + 20 + st.v * 0.8, sd0 = Math.random() < 0.5 ? -1 : 1;
    for (const sd of [sd0, -sd0]) for (const ds of [0, 5, -5, 10]) for (const off of [5.5, 4.4, 6.8]) { const s1 = sA + ds, d1 = X.at(X.A_.DT, s1) + sd * off; X.wpos(s1, d1, w0); let m = 1e9; for (let i = 0; i < T.length; i += 2) { const dx = T[i] - w0.x, dz = T[i + 1] - w0.z, q = dx * dx + dz * dz; if (q < m) m = q; } if (!TS || m > TS.m) TS = { m, s1, d1, sd }; }
    if (TS && TS.m < 3.2 * 3.2) { kind = 'CHASE CAM'; TS = null; } }
  lastKind = kind; r.lastShown = t;
  PH.full = Math.max(1, Math.min(PH.full || 1, FULLMEM[kind] ?? 2)); PH.gT = 0.3; S.lodK = Math.max(0.16, (S.lodK || 0.6) * 0.75); S.lodFast = -1;   /* (a cut: no reset to the bare minimum any more, see the note above) */
  shot = { id: r.id, kind, t: 0, T: kind === 'TRACKSIDE CAM' ? 6 : kind === 'JUMP CAM' ? 6 : 4.2 + Math.random() * 2, side: Math.random() < 0.5 ? -1 : 1, ev: !!ev };
  if (kind === 'TRACKSIDE CAM' || kind === 'JUMP CAM' || kind === 'FINISH CAM') {
    if (TS) shot.side = TS.sd;
    const s0 = kind === 'JUMP CAM' ? lip + 4 : kind === 'FINISH CAM' ? X.FIN + 6 : TS ? TS.s1 : st.s + 20 + st.v * 0.8, d0 = TS ? TS.d1 : X.at(X.A_.DT, s0) + shot.side * (kind === 'JUMP CAM' ? 6.5 : 5.5), w = { x: 0, z: 0 }; X.wpos(s0, d0, w);
    shot.fixed = true; shot.s0 = s0; shot.pos = new THREE.Vector3(w.x, Math.max(X.ground(s0, d0), X.lineY(s0, X.at(X.A_.DT, s0))) + (kind === 'JUMP CAM' ? 0.8 : 1.7), w.z);
    if (kind === 'FINISH CAM') shot.T = 5;
  }
  if (kind === 'CRASH CAM' && r.R) { const P = r.R.root.position, cp = E.camera.position, yaw = r.R.root.rotation.y; shot.sm0 = now(); shot.a0 = yaw + (Math.random() < 0.5 ? 1 : -1) * 1.1; shot.r0 = 5.2; void cp; smClear(shot, P); shot.T = 5.5; }
  ui.cam.textContent = kind; ui.cam.parentNode.classList.remove('flip'); void ui.cam.offsetWidth; ui.cam.parentNode.classList.add('flip');
  setLower(r, ev ? evText(r) : ''); E.snapCam(); shotCam(0, true);
}
function evText(r) { const ev = r.ev; if (!ev) return ''; if (ev.k === 'path') return ev.path === 'mud' ? 'STUCK IN THE MUD!' : ev.path === 'tunnel' ? 'SLOW IN THE TUNNEL!' : 'OVER THE ROCKS!'; if (ev.k === 'fin') return `FINISHED · ${fmt((r.finW - PH.goW) / 1000)}`;
  if (ev.k === 'trickq') { const i = X.TRICK_CLIPS.indexOf(ev.clip); return `SLOW-MO ${i >= 0 ? X.TRICKS[i] : 'TRICK'}… ANSWERING`; }
  if (ev.k === 'crash') return 'CRASHED! LOSING TIME';
  if (ev.k === 'up') return 'GETTING BACK UP';
  if (ev.k === 'boost') return ev.n >= 2 ? 'BOOST ×2!' : 'SPEED BOOST!';
  if (ev.k === 'slow') return 'WRONG PATH · SLOWED DOWN';
  if (ev.k === 'bad') return ev.clip === 'bush_land' ? 'WRONG WORD · CRASH!' : 'WRONG WORD!';
  if (ev.clip && ev.clip.startsWith('trick')) { const i = X.TRICK_CLIPS.indexOf(ev.clip); return `${X.TRICKS[Math.max(0, i)]}!`; } return 'RIGHT WORD!'; }
// (2026-12-06 night) the slow-mo orbit went round behind the forest's trunks: from the angles near where the camera was, the one (and the way
// round) whose next ~6 s of arc keeps the view to the rider clear of the trees
function smClear(sh, P) { const T = S.treeXY || []; if (!T.length) { sh.dir = 1; return; }
  const near = []; for (let i = 0; i < T.length; i += 2) { const dx = T[i] - P.x, dz = T[i + 1] - P.z; if (dx * dx + dz * dz < 196) near.push(dx, dz); }
  const bad = (a, r) => { const cx = Math.sin(a) * r, cz = Math.cos(a) * r; let n = 0; for (let i = 0; i < near.length; i += 2) for (const u of [1, 0.75, 0.5, 0.3]) { const dx = near[i] - cx * u, dz = near[i + 1] - cz * u; if (dx * dx + dz * dz < (u === 1 ? 2.6 : 1.7) ** 2) { n++; break; } } return n; };
  let best = null; for (const d of [0, 0.4, -0.4, 0.8, -0.8, 1.3, -1.3, 1.9, -1.9, 2.6, -2.6, Math.PI]) for (const dir of [1, -1]) { const a0 = sh.a0 + d; let n = Math.abs(d) * 0.4;
    for (let k = 0; k <= 8; k++) n += bad(a0 + dir * k * 0.24, 4.2 + (sh.r0 - 4.2) * Math.exp(-k * 0.7)); if (!best || n < best.n) best = { n, a0, dir }; if (best.n === 0) break; }
  sh.a0 = best.a0; sh.dir = best.dir; }
// (2026-12-06 night) a moving camera with a pine between it and the rider: it comes in closer, in front of that tree (eased by the camera's own smoothing)
function treePull(pos, P) { const T = S.treeXY; if (!T || !T.length) return; const dx = pos.x - P.x, dz = pos.z - P.z, L2 = dx * dx + dz * dz; if (L2 < 4) return; let uMin = 1;
  for (let i = 0; i < T.length; i += 2) { const tx = T[i] - P.x, tz = T[i + 1] - P.z; if (Math.abs(tx) > 14 || Math.abs(tz) > 14) continue; const u = (tx * dx + tz * dz) / L2; if (u < 0.1 || u > 1.3) continue;
    const ex = tx - dx * u, ez = tz - dz * u, rr = u > 0.75 ? 2.5 : 1.7; if (ex * ex + ez * ez < rr * rr) uMin = Math.min(uMin, u); }   /* (wider round the camera itself: a crown beside the lens fills a third of the picture) */
  if (uMin < 1.3) { const k = Math.max(0.42, Math.min(1, uMin) - 0.15); pos.x = P.x + dx * k; pos.z = P.z + dz * k; pos.y = P.y + (pos.y - P.y) * Math.max(0.6, k); } }
function losUp(pos, tgt) { if (!E.groundAt) return; let up = 0; for (const u of [0.2, 0.4, 0.6, 0.8]) { const x = pos.x + (tgt.x - pos.x) * u, z = pos.z + (tgt.z - pos.z) * u, y = pos.y + (tgt.y - pos.y) * u, g = E.groundAt(x, z); if (g + 0.45 > y) up = Math.max(up, (g + 0.45 - y) / (1 - u)); } pos.y += Math.min(3, up); }
function shotCam(rdt, first = false) {
  const r = R.get(shot.id); if (!r || !r.R) return; const P = r.R.root.position, yaw = r.R.root.rotation.y, fw = V.set(Math.sin(yaw), 0, Math.cos(yaw)), rt = V2.set(fw.z, 0, -fw.x).multiplyScalar(shot.side);
  let pos, look, k = 5, fov = 52;
  switch (shot.kind) {
    case 'CHASE CAM': pos = P.clone().addScaledVector(fw, -5.2).add(V3.set(0, 2.3, 0)); look = P.clone().addScaledVector(fw, 6).add(V3.set(0, 0.8, 0)); k = 5; fov = 54; break;
    case 'FRONT CAM': { const sa = r.st.s + 7.5, da = M.dFor(r.st, sa) + shot.side * 1.2, w = { x: 0, z: 0 }; X.wpos(sa, da, w); pos = new THREE.Vector3(w.x, X.lineY(sa, da) + 1.25, w.z); look = P.clone().add(V3.set(0, 0.85, 0)); k = 4; fov = 46; break; }   // (in front, on the trail itself: the rider rides at the camera)
    case 'HELI CAM': pos = P.clone().addScaledVector(fw, -13).addScaledVector(rt, 6).add(V3.set(0, 8.5, 0)); look = P.clone().addScaledVector(fw, 3).add(V3.set(0, 0.5, 0)); k = 2.5; fov = 48; break;
    case 'ONBOARD CAM': pos = P.clone().addScaledVector(rt, 3.4).addScaledVector(fw, -0.6).add(V3.set(0, 0.95, 0)); look = P.clone().addScaledVector(fw, 1.2).add(V3.set(0, 0.75, 0)); k = 8; fov = 44; break;
    // (2026-12-06 night) the slow-motion trick: a slow orbit round the rider from where the camera already was, closing in gently
    case 'SLOW-MO CAM': { const u = (now() - shot.sm0) / 1000, ang = shot.a0 + (shot.dir || 1) * u * 0.32, rad = shot.r0 + (4.2 - shot.r0) * (1 - Math.exp(-u * 0.9));
      pos = P.clone().add(V3.set(Math.sin(ang) * rad, 1.1 + 0.25 * Math.sin(u * 0.5), Math.cos(ang) * rad)); look = P.clone().add(V3.set(0, 0.85, 0)); k = 2.6; fov = 44; break; }
    case 'CRASH CAM': { const u = (now() - shot.sm0) / 1000, ang = shot.a0 + (shot.dir || 1) * u * 0.18;
      pos = P.clone().add(V3.set(Math.sin(ang) * 5.2, 1.7, Math.cos(ang) * 5.2)); look = P.clone().add(V3.set(0, 0.45, 0)); k = 3; fov = 46; break; }
    default: pos = shot.pos.clone(); look = P.clone().add(V3.set(0, 0.8, 0)); k = 40; fov = shot.kind === 'JUMP CAM' ? 46 : shot.kind === 'FINISH CAM' ? 42 : 34;
  }
  if (PH.fovK) { fov += PH.fovK > 0 ? 9 * PH.fovK : 5 * PH.fovK; PH.fovK = PH.fovK > 0 ? Math.max(0, PH.fovK - rdt / 1.6) : Math.min(0, PH.fovK + rdt / 1.2); }   /* (a boost: the lens widens and eases back) */
  if (!shot.fixed) { if (shot.kind !== 'ONBOARD CAM' && shot.kind !== 'FRONT CAM') treePull(pos, P); losUp(pos, P.clone().add(V3.set(0, 0.9, 0))); }
  if (first) M.lod(E, pos);
  E.cam(pos, look, k, fov); E.focusAt = P; E.focus = P.distanceTo(E.camera.position);
}
function gridCam(rdt = 0, u = -1) {
  const rows = Math.ceil(R.size / 4), sw = Math.sin(S.uT.value * 0.25) * 1.6;
  let pos, look, base;
  if (u < 0) {
    const s = -14, C0 = { x: 0, z: 0 }, d = X.at(X.A_.DT, s); X.wpos(s, d, C0); const yaw = M.headAt(s), fw = V.set(Math.sin(yaw), 0, Math.cos(yaw)), side = V2.set(fw.z, 0, -fw.x);
    base = new THREE.Vector3(C0.x, X.lineY(s, d), C0.z); pos = base.clone().addScaledVector(fw, 6.5 + rows * 0.9).addScaledVector(side, sw).add(V3.set(0, 2.4 + rows * 0.55, 0)); look = base.clone().addScaledVector(fw, -1.4 * rows).add(V3.set(0, 0.6, 0));   /* (higher and further back the more rows there are: the whole grid in the shot) */
  } else {
    // (the start: the same camera backs away down the trail in front of the leader, the pack riding at it; it rises and backs off a little more
    // as they spread out. Its spot follows the leader, only ever forwards, so no rider ever rides through it)
    let lead = -14; for (const r of R.values()) if (r.R && !r.gone) lead = Math.max(lead, r.st.s);
    const s = PH.camS = Math.max(PH.camS ?? -14, lead), k = Math.min(1, u / 4), w = { x: 0, z: 0 }, at = (q, h) => { const d = X.at(X.A_.DT, q); X.wpos(q, d, w); return new THREE.Vector3(w.x, X.lineY(q, d) + h, w.z); };
    base = at(s, 0); const sP = s + 6.5 + rows * 0.9 + 9 * k; pos = at(sP, 2.4 + rows * 0.55 + 2.6 * k); look = at(s - 1.4 * rows - 5 * k, 0.6);
    const yaw = M.headAt(sP); pos.add(V3.set(Math.cos(yaw), 0, -Math.sin(yaw)).multiplyScalar(sw)); treePull(pos, look); losUp(pos, look); S.s = s;
  }
  E.cam(pos, look, 3, 54); E.focusAt = base; E.focus = u >= 0 ? pos.distanceTo(base) : 7;
  if (ui.cam.textContent !== 'GRID CAM') { ui.cam.textContent = 'GRID CAM'; setLower(null, ''); }
}
function podiumCam() { if (S.pod && S.pod.on) S.pod.camera(E); if (ui.cam.textContent !== 'PODIUM CAM') ui.cam.textContent = 'PODIUM CAM'; }

// ---------- the screen: the tower, the lower third, the camera tag, the trail map, the name tags ----------
const CSS = `
/* (2026-12-03, Michal: "a new design for the tabs and buttons, like in the other games") the wooden trail-sign look of the phones' question card: planks, a darker wooden rim, cream insets, dark-brown label tabs (ChatGPT design: Mountain Bike/Broadcast UI design) */
.bc{position:fixed;inset:0;pointer-events:none;z-index:20;font-family:'Lilita One',sans-serif;color:#fff;--navy:rgba(16,20,46,.86);--gold:#ffc83a;--wood:linear-gradient(180deg,#e9bd84 0,#d6a468 55%,#c48f55 100%);--rim:#a8733f;--dk:#6b4526;--dk2:#4a2e17;--cream:#fff3d6;--ink:#3a2413}
.bcBrand{position:absolute;left:2.2vw;top:2.4vh;display:flex;align-items:center;gap:0;font-size:clamp(18px,2.1vw,36px);letter-spacing:.5px;padding:.12em .55em .16em;border-radius:.42em;background:linear-gradient(180deg,#fff9e8 0,#f8e9c8 100%);border:.15em solid #b9824e;box-shadow:0 0 0 .07em var(--dk),0 .16em 0 .07em var(--dk),0 .4em .7em rgba(0,0,0,.3)}
.bcBrand b{color:var(--ink);font-style:italic;font-weight:400;padding-right:.22em}.bcBrand i{color:#e8730f;font-style:italic}
.bcBrand u{width:1.3em;height:.9em;margin-left:.3em;background:conic-gradient(#fff 25%,#111 0 50%,#fff 0 75%,#111 0) 0 0/.45em .45em;transform:skewX(-14deg);border-radius:2px}
.bcTower{position:absolute;left:2.2vw;top:calc(2.4vh + clamp(40px,4.6vw,72px));width:clamp(270px,25vw,420px);background:radial-gradient(circle at 7px 7px,#d5d8de 0 2.2px,#5a3a1e 2.7px 3.7px,transparent 4.2px),radial-gradient(circle at calc(100% - 7px) 7px,#d5d8de 0 2.2px,#5a3a1e 2.7px 3.7px,transparent 4.2px),radial-gradient(circle at 7px calc(100% - 7px),#d5d8de 0 2.2px,#5a3a1e 2.7px 3.7px,transparent 4.2px),radial-gradient(circle at calc(100% - 7px) calc(100% - 7px),#d5d8de 0 2.2px,#5a3a1e 2.7px 3.7px,transparent 4.2px),linear-gradient(180deg,#c9965c 0,#b9824e 50%,#a8733f 100%);border-radius:14px;padding:13px 11px 8px;box-shadow:inset 0 0 0 2px rgba(255,225,170,.35),0 0 0 2px var(--dk),0 5px 0 2px var(--dk),0 14px 26px rgba(0,0,0,.35);overflow:hidden}
.bcTower .rows{position:relative}
.bcRow{position:absolute;left:0;right:0;display:flex;align-items:center;gap:.5em;padding:0 .6em;border-radius:7px;transition:transform .55s cubic-bezier(.2,.9,.25,1.15);font-size:var(--fs,18px);white-space:nowrap;color:var(--ink);background:linear-gradient(180deg,#fff9e8 0,#f8e9c8 100%);box-shadow:inset 0 0 0 2px #e2c79b,inset 0 -3px 0 2px rgba(150,110,60,.14),0 0 0 1.5px var(--dk)}
.bcRow.p1{background:linear-gradient(180deg,#ffe98f 0,#ffcf47 55%,#f3ad22 100%);box-shadow:inset 0 0 0 2px #fff0a8,inset 0 -3px 0 2px rgba(150,90,0,.2),0 0 0 1.5px var(--dk)}
.bcRow .pos{width:1.4em;text-align:center;font-size:1.15em}.bcRow .av{width:1.7em;height:1.7em;border-radius:50%;background:#fff center/cover no-repeat;box-shadow:0 0 0 .14em var(--c);flex:none}
.bcRow .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;letter-spacing:.3px}.bcRow .gap{font-family:Nunito,sans-serif;font-weight:900;font-size:.8em;min-width:3em;text-align:right;opacity:.92}
.bcRow .ar{width:1em;text-align:center;font-size:.8em}.bcRow .ar.up{color:#1f8a3a}.bcRow .ar.dn{color:#c7323f}.bcRow.p1 .ar.up{color:#13802e}
.bcRow .stk{font-size:.72em;padding:.12em .45em;border-radius:99px;background:linear-gradient(180deg,#ff8a2b,#e5480f);color:#fff;display:none}.bcRow .stk.on{display:inline-block}
.bcRow.out{opacity:.45;filter:saturate(.4)}.bcRow.flash{animation:bcFlash .9s}.bcRow.focus .nm{text-decoration:underline;text-decoration-thickness:.12em;text-underline-offset:.18em}
@keyframes bcFlash{0%{filter:brightness(1.6)}100%{filter:none}}
.bcTower .foot{font-family:Nunito,sans-serif;font-weight:900;font-size:12px;text-align:center;color:#fff3d6;text-shadow:0 1px 0 #6b4526;margin-top:5px}
.bcMap{position:absolute;right:2.2vw;top:calc(2.4vh + 12px);background:#2f5d3c;border:5px solid #b9824e;border-radius:14px;padding:16px 10px 5px;box-shadow:0 0 0 2px var(--dk),0 5px 0 2px var(--dk),0 14px 22px rgba(0,0,0,.3);display:flex;flex-direction:column;align-items:center;gap:2px}
.bcMap b{position:absolute;left:50%;top:-16px;transform:translateX(-50%);white-space:nowrap;padding:3px 14px 5px;border-radius:9px;background:var(--dk);box-shadow:0 0 0 2px var(--dk2);color:var(--cream);font-weight:400;font-size:clamp(13px,1.3vw,22px);letter-spacing:.6px}.bcMap svg{width:clamp(220px,22vw,380px);height:auto;overflow:visible}
.bcLower{position:absolute;left:2.2vw;bottom:3vh;display:flex;align-items:center;gap:.6em;font-size:clamp(20px,2.6vw,44px);transform:translateX(-120%);transition:transform .45s cubic-bezier(.2,.9,.3,1.1)}
.bcLower.on{transform:none}.bcLower .av{width:2.2em;height:2.2em;border-radius:50%;background:#fff center/cover no-repeat;box-shadow:0 0 0 .12em #b9824e,0 0 0 .18em var(--dk),0 .16em 0 .18em var(--dk),0 6px 14px rgba(0,0,0,.4);flex:none}
.bcLower .bar{display:flex;align-items:center;gap:.5em;color:var(--ink);background:linear-gradient(180deg,#fff9e8 0,#f8e9c8 100%);border:.14em solid #b9824e;padding:.12em .8em .18em;border-radius:.42em;box-shadow:0 0 0 .055em var(--dk),0 .14em 0 .055em var(--dk),0 .3em .5em rgba(0,0,0,.3)}
.bcLower .ev{font-size:.7em;padding:.12em .55em .16em;border-radius:.4em;color:#fff;background:#d8404d;box-shadow:0 0 0 .1em #7d1f28;display:none}.bcLower .ev.good{background:#3faa55;box-shadow:0 0 0 .1em #1f5a2e}.bcLower .ev.on{display:inline-block;animation:bcPop .4s cubic-bezier(.2,1.6,.4,1)}
@keyframes bcPop{0%{transform:scale(.5)}100%{transform:none}}
.bcCam{position:absolute;right:2.2vw;bottom:3vh;display:flex;flex-direction:column;align-items:center;font-size:clamp(16px,1.8vw,30px)}
.bcCam b{position:relative;z-index:1;margin-bottom:-.32em;background:linear-gradient(180deg,#f3505a,#cf1f2c);padding:.06em .7em .12em;border-radius:.36em;font-style:normal;font-weight:400;letter-spacing:.6px;box-shadow:inset 0 0 0 .07em rgba(255,255,255,.3),0 0 0 .07em #7d1f28,0 .12em 0 .07em #7d1f28}.bcCam span{color:var(--ink);background:linear-gradient(180deg,#fff9e8 0,#f8e9c8 100%);border:.15em solid #b9824e;border-radius:.42em;padding:.38em .9em .16em;letter-spacing:.4px;box-shadow:0 0 0 .07em var(--dk),0 .16em 0 .07em var(--dk),0 6px 18px rgba(0,0,0,.35)}.bcCam.flip span{animation:bcPop .35s}
.bcTag{position:fixed;left:0;top:0;z-index:19;pointer-events:none;font:400 15px/1 'Lilita One',sans-serif;color:#3a2413;padding:3px 9px 4px;border-radius:8px;background:#fff3d6;box-shadow:inset 0 0 0 2px var(--c),0 0 0 1.5px #6b4526,0 2px 0 1.5px #6b4526;transform:translate(-50%,-100%);white-space:nowrap;display:none}
.bc.pod .bcTower,.bc.pod .bcMap{display:none}
.bcRes{position:fixed;inset:0;z-index:40;display:none;align-items:center;justify-content:center;background:rgba(8,10,28,.55);pointer-events:none}
.bcRes.on{display:flex;animation:bcFade .5s}@keyframes bcFade{0%{opacity:0}}
.bcResIn{background:linear-gradient(180deg,#c9965c 0,#b9824e 50%,#a8733f 100%);border-radius:20px;padding:16px 22px 20px;box-shadow:inset 0 0 0 3px rgba(255,225,170,.35),0 0 0 3px #6b4526,0 7px 0 3px #6b4526,0 24px 60px rgba(0,0,0,.5);max-height:88vh;overflow:auto;min-width:min(720px,90vw)}
.bcResIn h2{margin:0 auto 12px;width:max-content;max-width:100%;padding:.12em .7em .2em;border-radius:.3em;background:#6b4526;box-shadow:0 0 0 2px #4a2e17;text-align:center;font:400 clamp(24px,2.8vw,44px)/1 'Lilita One',sans-serif;color:#fff3d6;letter-spacing:1px}
.bcResIn ol{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(340px,100%),1fr));gap:6px 18px}
.bcResIn li{display:flex;align-items:center;gap:10px;padding:5px 10px;border-radius:9px;background:linear-gradient(180deg,#fff9e8 0,#f8e9c8 100%);box-shadow:inset 0 0 0 2px #e2c79b,0 0 0 1.5px #6b4526;font:400 clamp(16px,1.5vw,24px)/1.1 'Lilita One',sans-serif;color:#3a2413}
.bcResIn li.p1{background:linear-gradient(180deg,#ffe98f,#ffcf47 55%,#f3ad22);box-shadow:inset 0 0 0 2px #fff0a8,0 0 0 1.5px #6b4526;color:#3a2413}.bcResIn li.out{opacity:.45}
.bcResIn li b{width:1.6em;text-align:center}.bcResIn li i{width:1.8em;height:1.8em;border-radius:50%;background:#fff center/cover no-repeat;flex:none}
.bcResIn li span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis}.bcResIn li em,.bcResIn li u,.bcResIn li s{font:900 .72em/1 Nunito,sans-serif;font-style:normal;text-decoration:none;opacity:.9;white-space:nowrap}
#banner{z-index:30}
#bcSpeed{position:fixed;inset:0;z-index:2;pointer-events:none;overflow:hidden}#bcSpeed i{position:absolute;inset:-30%;opacity:0}
#bcSpeed i:first-child{background:repeating-conic-gradient(from 3deg at 50% 52%,rgba(255,255,255,0) 0deg 4deg,rgba(255,255,255,.7) 4.3deg 4.8deg,rgba(255,255,255,0) 5.2deg 8deg);-webkit-mask:radial-gradient(circle at 50% 52%,transparent 0 32%,#000 64%);mask:radial-gradient(circle at 50% 52%,transparent 0 32%,#000 64%)}
#bcSpeed i:last-child{background:radial-gradient(circle at 50% 50%,transparent 40%,rgba(30,60,120,.5) 100%)}
#bcSpeed.go i:first-child{animation:bcSpd 1.6s ease-out forwards}#bcSpeed.slow i:last-child{animation:bcSlw 1.3s ease-out forwards}
@keyframes bcSpd{0%{opacity:0;transform:scale(1.25) rotate(0)}12%{opacity:1}55%{opacity:.85;transform:scale(1) rotate(5deg)}100%{opacity:0;transform:scale(.92) rotate(8deg)}}@keyframes bcSlw{0%{opacity:0}15%{opacity:1}100%{opacity:0}}
.bc::before,.bc::after{content:'';position:fixed;left:0;right:0;height:0;background:#05060d;z-index:-1;transition:height .6s ease;pointer-events:none}.bc::before{top:0}.bc::after{bottom:0}
.bc.slowmo::before,.bc.slowmo::after{height:7vh}
.bc.slowmo .bcCam b{background:linear-gradient(180deg,#7b5cff,#4a2fd1);box-shadow:inset 0 0 0 .07em rgba(255,255,255,.3),0 0 0 .07em #2a1a7d,0 .12em 0 .07em #2a1a7d}`;
function buildUi() {
  const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  const el = document.createElement('div'); el.className = 'bc';
  el.innerHTML = `<div class="bcBrand"><b>FOXINO</b><i>SPORTS</i><u></u></div><div class="bcTower"><div class="rows"></div><div class="foot"></div></div>
    <div class="bcMap"><b>MOUNTAIN BIKE</b><svg viewBox="0 0 ${BMAP_W} ${BMAP_H}" style="overflow:hidden"><g class="world">${X.mapWorld()}</g></svg></div>
    <div class="bcLower"><i class="av"></i><div class="bar"><span class="nm"></span><span class="ev"></span></div></div><div class="bcCam"><b>LIVE</b><span>GRID CAM</span></div>`;
  document.body.appendChild(el);
  const res = document.createElement('div'); res.className = 'bcRes'; document.body.appendChild(res);
  ui = { el, rows: el.querySelector('.rows'), foot: el.querySelector('.foot'), map: el.querySelector('.bcMap b'), svg: el.querySelector('svg'), dots: el.querySelector('.dots'), lower: el.querySelector('.bcLower'), lav: el.querySelector('.bcLower .av'), lnm: el.querySelector('.bcLower .nm'), lev: el.querySelector('.bcLower .ev'), cam: el.querySelector('.bcCam span'), res };
  // (2026-12-06 night) the trail map: the real trail from above at its real scale (mtb.js mapWorld), a window that follows the rider on camera
  ui.world = el.querySelector('.world'); ui.kicks = el.querySelector('.kicks'); X.mapKicks(ui.kicks);

}
function addRiderUi(r) {
  const row = document.createElement('div'); row.className = 'bcRow'; row.style.setProperty('--c', r.col);
  row.innerHTML = `<span class="pos"></span><i class="av" style="background-image:url(ui/mtb/${HEADS[r.rider]}.webp)"></i><span class="nm"></span><span class="gap"></span><span class="ar"></span><span class="stk"></span>`;
  ui.rows.appendChild(row); r.row = row; r.rowEl = { pos: row.children[0], nm: row.children[2], gap: row.children[3], ar: row.children[4], stk: row.children[5] }; r.rowEl.nm.textContent = r.name;
  const tag = document.createElement('div'); tag.className = 'bcTag'; tag.style.setProperty('--c', r.col); tag.textContent = r.name; document.body.appendChild(tag); r.tag = tag;
  const dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle'); dot.setAttribute('vector-effect', 'non-scaling-stroke'); dot.setAttribute('fill', r.col); dot.setAttribute('stroke', '#10142e'); dot.setAttribute('stroke-width', '2'); ui.dots.appendChild(dot); r.dot = dot;
}
function towerTick(t, rdt) {
  towerT -= rdt; if (towerT > 0) return; towerT = 0.25;
  const L = order(), n = L.length, avail = innerHeight - (2.4 * innerHeight / 100 + Math.min(72, Math.max(40, innerWidth * 0.046))) - innerHeight * 0.2, rowH = Math.max(22, Math.min(46, Math.floor(avail / Math.max(1, n))));
  ui.rows.style.height = `${rowH * n}px`; ui.rows.style.setProperty('--fs', `${Math.round(rowH * 0.42)}px`);
  ui.foot.textContent = n ? `${n} RIDER${n > 1 ? 'S' : ''}${PH.phase === 'grid' ? ' ON THE GRID' : ''}` : 'WAITING FOR RIDERS';
  const lead = L[0], fr = shot && R.get(shot.id);
  L.forEach((r, i) => { const p = i + 1, el = r.rowEl;
    if (PH.phase === 'race' && r.place && p !== r.place) { r.arrow = { d: p < r.place ? 1 : -1, t: t + 3000 }; if (p < r.place && p <= 3) r.row.classList.remove('flash'), void r.row.offsetWidth, r.row.classList.add('flash'); }
    r.place = p; r.row.style.transform = `translateY(${i * rowH}px)`; r.row.style.height = `${rowH - 4}px`;
    r.row.classList.toggle('p1', i === 0 && PH.phase !== 'grid'); r.row.classList.toggle('out', r.gone); r.row.classList.toggle('focus', r === fr);
    el.pos.textContent = p;
    let gap = '--';
    if (PH.phase === 'grid' || PH.phase === 'count') gap = '';
    else if (r.gone) gap = 'OUT';
    else if (r.lost) gap = 'WIFI…';
    else if (i > 0 && lead) { if (r.fin && lead.fin) gap = `+${((r.finW - lead.finW) / 1000).toFixed(1)}s`; else { const mi = Math.floor(((r.net ? r.net.s : -14) + 14) / MARK), lt = lead.pass[mi]; gap = lt != null ? `+${Math.max(0, (t - lt) / 1000).toFixed(1)}s` : ''; } }
    else if (r.fin) gap = fmt((r.finW - PH.goW) / 1000);
    el.gap.textContent = gap;
    const a = r.arrow.t > t ? r.arrow.d : 0; el.ar.textContent = a > 0 ? '▲' : a < 0 ? '▼' : ''; el.ar.className = `ar ${a > 0 ? 'up' : a < 0 ? 'dn' : ''}`;
    el.stk.textContent = `🔥 ${r.streak}`; el.stk.classList.toggle('on', r.streak >= 2 && !r.gone);
  });
}
function mapTick(fr) {
  for (const r of R.values()) { const p = r.R ? r.R.root.position : null; if (!p) continue; r.dot.setAttribute('cx', p.x.toFixed(1)); r.dot.setAttribute('cy', p.z.toFixed(1)); r.dot.setAttribute('r', ((r === fr ? 7.5 : 5) / BMAP_K).toFixed(2)); r.dot.setAttribute('stroke', r === fr ? '#fff' : '#10142e'); r.dot.style.opacity = r.gone ? 0.3 : 1; }
  { const c = fr && fr.R ? fr.R.root.position : order()[0] && order()[0].R ? order()[0].R.root.position : null; if (c) { ui.mcx = ui.mcx == null ? c.x : ui.mcx + (c.x - ui.mcx) * 0.12; ui.mcz = ui.mcz == null ? c.z : ui.mcz + (c.z - ui.mcz) * 0.12; ui.world.setAttribute('transform', X.mapXf('right', BMAP_W, BMAP_H, ui.mcx, ui.mcz, BMAP_K)); } }
  if (fr) ui.dots.appendChild(fr.dot);   // (the one on camera on top)
  let lbl = 'MOUNTAIN BIKE';
  if (PH.phase === 'grid' || PH.phase === 'count') lbl = 'THE START'; else if (PH.phase === 'podium' || PH.phase === 'results') lbl = 'THE BIKE PARK';
  else if (fr) { const s = fr.st.s, j = X.JUMPS.findIndex((j0) => s > j0 - 26 && s < j0 + 26), f = X.forkAt(s + 10);
    lbl = j >= 0 ? `JUMP ${j + 1} · ${X.JNAMES[j]}` : f >= 0 ? `FORK ${f + 1} OF ${X.FORKS.length}` : s > X.BW0 - 20 && s < X.DROP + 10 ? 'THE BIG DROP' : s >= X.FIN - 25 ? 'THE FINISH' : X.ZONES[X.zoneAt(s)].name; }
  if (ui.map.textContent !== lbl) ui.map.textContent = lbl;
}
function setLower(r, ev) {
  if (!r) { ui.lower.classList.remove('on'); return; }
  ui.lower.classList.add('on'); ui.lav.style.backgroundImage = `url(ui/mtb/${HEADS[r.rider]}.webp)`; ui.lav.style.boxShadow = `0 0 0 .12em ${r.col},0 6px 14px rgba(0,0,0,.4)`; ui.lowerR = r;
  ui.lev.textContent = ev; ui.lev.className = `ev${ev ? ' on' : ''}${ev && !/CRASH|BAILED|MUD|ROCK|WRONG|TUNNEL|SLOWED|LOSING/.test(ev) ? ' good' : ''}`; ui.lowerEvT = now() + 3000; ui.lowerTxt = '';
}
function lowerTick(t) {
  const r = ui.lowerR; if (!r || !ui.lower.classList.contains('on')) return;
  const txt = `${r.name} · P${r.place || '–'}${r.streak >= 2 ? ` · 🔥 ${r.streak} STREAK` : ''}`; if (txt !== ui.lowerTxt) { ui.lowerTxt = txt; ui.lnm.textContent = txt; }
  // a fresh event on the rider on camera shows at once; the event tag goes after 3 s
  if (r.ev && t - r.ev.t < 2600 && ui.lowerEvFor !== r.ev) { const e2 = evText(r); if (e2 && (r.ev.clip || t - r.ev.t > 900 || r.ev.k !== 'bad')) { ui.lowerEvFor = r.ev; ui.lev.textContent = e2; ui.lev.className = `ev on${/CRASH|BAILED|MUD|ROCK|WRONG|TUNNEL|SLOWED|LOSING/.test(e2) ? '' : ' good'}`; ui.lowerEvT = t + 3000; } }
  if (ui.lowerEvT && t > ui.lowerEvT) { ui.lev.className = 'ev'; ui.lowerEvT = 0; }
}
function tags(list, fr) {
  const W = innerWidth, H = innerHeight;
  for (const r of list) { const show = !r.gone && r !== fr && PH.phase !== 'podium' && PH.phase !== 'results' && r.cd < 140;
    if (!show) { if (r.tagOn) { r.tag.style.display = 'none'; r.tagOn = false; } continue; }
    V.copy(r.R.root.position); V.y += 2.15; V.project(E.camera); const ok = V.z < 1 && Math.abs(V.x) < 1.05 && Math.abs(V.y) < 1.05;
    if (!ok) { if (r.tagOn) { r.tag.style.display = 'none'; r.tagOn = false; } continue; }
    if (!r.tagOn) { r.tag.style.display = 'block'; r.tagOn = true; }
    r.tag.style.left = `${((V.x * 0.5 + 0.5) * W).toFixed(0)}px`; r.tag.style.top = `${((-V.y * 0.5 + 0.5) * H).toFixed(0)}px`; r.tag.style.opacity = r.cd > 90 ? 0.6 : 1; }
}

// ---------- (tests) smoothness: what a viewer sees, frame by frame ----------
const SM = { jC: 0, jT: 0, jO: 0, n: 0, back: 0, jolt: 0, accSum: 0, acc: [], lag: [], freeze: 0, snap: 0, frames: 0, dtSum: 0, dly: [] };
function smoothTick(list, rdt) {
  if (PH.phase !== 'race' || rdt <= 0 || rdt > 0.1) { for (const r of list) r.pS = null; return; } SM.frames++; SM.dtSum += rdt;
  for (const r of list) { const st = r.st, tr = fake && fake.truth(r.id);
    if (r.pS == null || r.gone || st.s < 2 || r.fin || (r.net && (r.net.crash || r.net.fin))) { r.pS = st.s; r.pV = null; continue; }
    const ds = st.s - r.pS, vd = ds / rdt; r.pS = st.s;
    if (r.snapF) { r.snapF = false; SM.snap++; r.pV = null; continue; } if (r.clampF) { r.clampF = false; r.clampT = now(); r.pV = null; continue; }
    if (tr) { if (r.pTV != null && Math.abs(tr.v - r.pTV) / rdt > 40) r.tJoltT = now(); r.pTV = tr.v; }
    SM.n++; if (ds < -0.002) SM.back++;
    if (r.pV != null) { const a = Math.abs(vd - r.pV) / rdt; SM.accSum += a; if (SM.acc.length < 200000) SM.acc.push(a); if (a > 40) { SM.jolt++; const w = now(); if (r.clampT && w - r.clampT < 1500) SM.jC++; else if ((r.tJoltT && w - r.tJoltT < 1500) || (r.kickT && w - r.kickT < 600)) SM.jT++; else SM.jO++; } }
    r.pV = vd; if (tr) { if (SM.lag.length < 200000) SM.lag.push(tr.s - st.s); if (tr.v > 3 && vd < 0.5) SM.freeze++; }
    if (r.dlyC != null && SM.dly.length < 200000) SM.dly.push(r.dlyC); } }
function smoothSum() {
  const q = (a, p) => { if (!a.length) return null; const b = [...a].sort((x, y) => x - y); return +b[Math.min(b.length - 1, Math.floor(p * b.length))].toFixed(2); }, mean = (a) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : null), sd = (a) => { const m = mean(a); return a.length ? Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / a.length) : null; };
  return { joltAfterWaitBehind: SM.jC, joltAfterRealSpeedChange: SM.jT, joltOther: SM.jO, riderFrames: SM.n, fps: SM.dtSum ? +(SM.frames / SM.dtSum).toFixed(1) : 0, backPct: SM.n ? +(100 * SM.back / SM.n).toFixed(2) : 0, joltPct: SM.n ? +(100 * SM.jolt / SM.n).toFixed(2) : 0, accMean: SM.acc.length ? +(SM.accSum / SM.acc.length).toFixed(2) : 0, accP95: q(SM.acc, 0.95), accP99: q(SM.acc, 0.99),
    freezePct: SM.n ? +(100 * SM.freeze / SM.n).toFixed(2) : 0, snaps: SM.snap, lagMean: SM.lag.length ? +mean(SM.lag).toFixed(2) : null, lagSd: SM.lag.length ? +sd(SM.lag).toFixed(2) : null, lagP99: q(SM.lag.map(Math.abs), 0.99), dlyMean: SM.dly.length ? +mean(SM.dly).toFixed(0) : null }; }

// ---------- ?fake=N: riders that ride by themselves (tests and a demo without phones) ----------
// (2026-12-06, tests) &net=bad|ok: their states come over a pretend network: late by a random amount (bad: 40-500 ms, often more, now and then a
// 0.6-1.5 s stall that lets a pile come at once), some lost (bad: 10%), always in order, stamped with the sender's clock (tp) like a phone's
const NETSIM = new URLSearchParams(location.search).get('net');
const NQ = [];
function netSend(id, m) {
  if (!NETSIM) return netState(id, m); const w = Date.now(); m.tp = w; const bad = NETSIM === 'bad';
  if (bad && Math.random() < 0.1) return;   // (lost)
  if (bad && Math.random() < 0.04) NETSIM_stall = w + 600 + Math.random() * 900;
  const d = bad ? 40 + Math.min(1200, -Math.log(1 - Math.random()) * 140) : 20 + Math.random() * 40, at = Math.max(w + d, NETSIM_stall || 0, NQ.length ? NQ[NQ.length - 1].at : 0);
  NQ.push({ at, id, m });
}
let NETSIM_stall = 0;
function netPump() { const w = Date.now(); while (NQ.length && NQ[0].at <= w) { const q = NQ.shift(); netState(q.id, q.m); } }
const FAKE_NAMES = ['MIA', 'LEO', 'NOAH', 'ELLA', 'LUCAS', 'SOPHIA', 'JACK', 'EMMA', 'RYAN', 'OLIVIA', 'ADAM', 'EVA', 'TOM', 'ANNA', 'MAX', 'LILY', 'BEN', 'ZOE', 'SAM', 'NINA'];
function startFake(n) {
  const riders = ['fox', 'rob', 'bear', 'hare', 'cat', 'raccoon', 'otter', 'panda'];
  setPlayers(Array.from({ length: n }, (_, i) => ({ id: 'f' + i, name: FAKE_NAMES[i], rider: riders[i % riders.length], helm: Math.floor(i / riders.length) })));   /* (the same skin every 8th: each one's own helmet colour, as the class host gives them) */
  const F = Array.from({ length: n }, (_, i) => ({ id: 'f' + i, pace: 0.9 + Math.random() * 0.22, acc: 0.55 + Math.random() * 0.4 }));
  const QS = [...X.FORKS.map((f) => f - 8), ...X.JUMPS.map((j) => j + 5)].sort((a, b) => a - b);
  fake = {
    truth(id) { const f = F.find((x) => x.id === id); return f ? { s: f.s, v: f.ask > 0 ? (f.jq ? f.v * 0.12 : 0) : f.v } : null; },
    reset() { for (const f of F) Object.assign(f, { s: -14, v: 0, y: 0, vy: 0, air: false, lane: 1, q: 0, ask: 0, right: 0, asked: 0, streak: 0, pts: 0, fin: false, finT: 0, t: 0, clip: 'idle_start', clipT: 0, kind: 'main', send: 0, jq: 0, crash: 0, roll: 0, late: false, jumpI: -1, boostT: 0, bo: 0, slT: 0, up: 0, kick: null, pk: -14 }); },
    tick(dt) {
      netPump(); if (PH.phase !== 'race') return;
      for (const f of F) {
        f.t += dt; f.clipT -= dt;
        // (2026-12-06) a jump's question as on the phones: off the lip into a slow-motion trick (jq) while answering; right = the trick, wrong =
        // a bail; about 1 in 5 run out of time: they fall at the landing and start again at the foot of the jump
        const jts = 0.12;
        if (f.crash > 0) { f.crash -= dt; f.up = f.crash < 0.9 ? 1 : 0; f.clip = f.up ? 'ready' : 'bush_land'; f.clipT = 1; if (!f.air) { f.v = Math.max(0, f.v - 7 * dt); f.s += f.v * dt; f.roll += ((f.up ? 0 : 1.32) - f.roll) * (1 - Math.exp(-(f.up ? 4 : 7) * dt)); }
          if (f.crash <= 0) { f.up = 0; f.v = 2.2; f.roll = 0; f.clip = 'pedal'; f.clipT = 0; } }   /* (as on the phones since tonight: lies there, gets up, pedals off: no jump back) */
        else if (f.ask > 0) { f.ask -= dt; if (f.jq) { f.s += f.v * dt * jts; f.vy -= 9.8 * dt * jts; f.y += f.vy * dt * jts; const g2 = X.lineY(f.s, X.at(X.A_.DT, f.s)); if (f.vy < 0 && f.y < g2 + 0.3) { f.y = g2 + 0.3; f.vy = Math.max(f.vy, -0.2); } }
          if (f.ask <= 0) {
            if (f.jq && f.late) { f.asked++; f.streak = 0; f.jq = 0; f.crash = 2.6; f.clip = 'bush_land'; f.clipT = 2.6; f.roll = 0; }   // (no answer in time: the fall)
            else { const ok = Math.random() < f.acc; f.asked++; if (ok) { f.right++; f.streak++; f.pts += 100 + 50 * Math.min(9, f.streak - 1); } else f.streak = 0;
              if (f.jq) { f.jq = 0; if (ok) { f.vy = Math.max(f.vy, 0) + 1.8; f.clipT = 1.3; } else { f.clip = 'bush_land'; f.clipT = 1.3; f.v *= 0.8; } }
              else { const fi = X.FORKS.findIndex((ff) => ff + X.FLEN > f.s), good = S.forkFlow ? S.forkFlow[Math.max(0, fi)] : 1; f.lane = ok ? good : [0, 1, 2].filter((l) => l !== good)[Math.random() < 0.5 ? 0 : 1]; f.kind = 'main'; f.laneTo = (X.FORKS[fi] ?? f.s) + X.FLEN - 6;
                if (!ok) { f.clip = 'wobble'; f.clipT = 1; f.v *= 0.7; f.slT = 1.2; } else { f.v += 2.5; f.boostT = 1.8; f.bo = 1; } } } } }   /* (right: the boost; wrong: slowed down; every path is as long, the right one has the second kicker) */
        else if (!f.fin) {
          const g = X.at(X.A_.G, f.s), vt = X.cl(8 + 36 * g, 7.4, 15) * f.pace * (f.boostT > 0 ? 1.25 : 1);
          if (f.boostT > 0) { f.boostT -= dt; if (f.boostT <= 0) f.bo = 0; } if (f.slT > 0) f.slT -= dt;
          { const fi = X.forkAt(f.s); if (fi >= 0 && !f.air) for (const lip of X.kickLips(fi, f.lane)) if (f.pk < lip && f.s >= lip) { f.air = true; f.vy = f.v * 0.3 + 0.5; f.y = X.lineY(f.s, X.at(X.A_.DT, f.s)) + 0.85; f.kick = { second: lip - X.FORKS[fi] > 50 }; f.clip = 'air'; f.clipT = 0.3; } }   /* (the kickers in the forks: a hop; the right path's second one: another boost) */
          f.v += (vt - f.v) * (1 - Math.exp(-0.8 * dt)); f.s += f.v * dt;
          if (f.q < QS.length && f.s >= QS[f.q]) { const ji = X.JUMPS.findIndex((j) => Math.abs(QS[f.q] - (j + 5)) < 0.5); f.q++;
            if (ji >= 0) { f.jumpI = ji; f.late = Math.random() < 0.2; f.ask = f.late ? 9 : 1.5 + Math.random() * 3; f.jq = 1; f.air = true; f.y = X.lineY(f.s, X.at(X.A_.DT, f.s)); f.vy = 3.2; f.clip = X.TRICK_CLIPS[Math.min(5, Math.max(0, f.streak))]; f.clipT = 99; }
            else f.ask = 1.5 + Math.random() * 3; }
          if (f.laneTo && f.s > f.laneTo) { f.lane = 1; f.kind = 'main'; f.laneTo = 0; } else if (f.laneTo && X.forkAt(f.s) < 0) f.kind = 'main';
          f.pk = f.s; if (f.s >= X.FIN) { f.fin = true; f.finT = f.t; }
        } else f.v = Math.max(0, f.v - 6 * dt), f.s += f.v * dt;
        const gy = X.lineY(f.s, X.at(X.A_.DT, f.s));
        if (f.air) { if (f.ask <= 0) { f.vy -= 9.8 * dt; f.y += f.vy * dt; } if (f.y <= gy && f.vy < 0) { f.air = false; if (!f.crash) { f.clip = 'land'; f.clipT = 0.5; } if (f.kick && f.kick.second && !f.crash) { f.boostT = 1.8; f.bo = (f.bo || 0) + 1; f.v += 2; } f.kick = null; } } else f.y = gy;
        if (f.clipT <= 0 && !f.crash) f.clip = f.air ? 'air' : f.v > 0.5 ? 'pedal' : 'stand';
        f.send -= dt; if (f.send <= 0) { f.send = 0.25; const jq = f.jq && f.ask > 0;
          netSend(f.id, { s: f.s, vv: f.ask > 0 && !jq ? 0 : f.v, lane: f.lane, air: f.air, y: f.y, vy: f.vy, clip: f.clip, fin: f.fin, finT: f.finT, t: f.t, ask: f.ask > 0, right: f.right, asked: f.asked, streak: f.streak, pts: f.pts, kind: f.kind,
            jq: jq ? 1 : 0, ts: jq ? jts : 1, cts: /^trick_/.test(f.clip) ? (jq ? jts * 0.6 : 1.4) : undefined, crash: f.crash > 0 ? 1 : 0, roll: f.crash > 0 ? f.roll : undefined, bo: f.bo, sl: f.slT > 0 ? 1 : 0, up: f.up, tk: jq ? Math.min(5, Math.max(0, f.streak)) : undefined }); }
      }
    },
  };
  fake.reset();
  if (window.parent === window) setTimeout(go, 4000);
}

export default { start, update };
