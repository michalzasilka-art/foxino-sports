// PENALTY STAR, the new look: Rob the Robot (23 Dec 2026, C2). Model and clips: Blender C, sports/models/rob2/rob.glb + rob.json.
// The same handle as Foxino's: R.do('dive_high_L', t, k, dt, air) puts him into that clip at that second. His clips keep the feet's middle at 0, 0, 0; the game moves R.root.
import * as THREE from './lib/three.module.min.js';
import { GLTFLoader } from './lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { toyMaterial } from '/sports/toy/toykit.js?v=4';

const DIR = '/sports/models/rob2/', V = THREE.Vector3, V3 = V, Q4 = THREE.Quaternion, TAU = Math.PI * 2, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (t) => { t = cl(t); return t * t * (3 - 2 * t); };
const KIND = { M_ToyShiny: 'shiny', M_ToyMetal: 'metal', M_Toy: 'plastic', M_ToyCloth: 'cloth', M_ToyGlow: 'glow' };
export const ROB_V = 2;

export async function makeRobot(E, { height = 1.7, low = false } = {}) {
  const [J, gltf] = await Promise.all([fetch(`${DIR}rob.json?v=${ROB_V}`).then((r) => r.json()), new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(`${DIR}rob.glb?v=${ROB_V}`)]);
  const root = new THREE.Group(), s = height / J.size.head_top; root.name = 'rob'; root.add(gltf.scene); root.scale.setScalar(s); E.scene.add(root);
  // ---------- parts: three levels of detail, six faces, the toy material (kick: he is not darkened with the stadium)
  const N = {}, L = [[], [], []], FACE = {}, mats = {}, glow = {}; gltf.scene.traverse((o) => { if (o.name) N[o.name] = o; });
  const partOf = (o) => { for (let p = o; p && p !== root; p = p.parent) if (/^(Body|Screen|Hatch|Heart|Face)/.test(p.name)) return p.name; return ''; };
  gltf.scene.traverse((o) => { if (!o.isMesh) return; const n = partOf(o), f = n.match(/^Face_([a-z]+)/), l = +(n.match(/_LOD(\d)/) || [0, 0])[1], part = n.replace(/_LOD\d.*/, '').replace(/_\d+$/, ''), kind = KIND[o.material.name] || 'plastic', own = part === 'Hatch' || part === 'Heart' ? part : '', id = kind + own;
    mats[id] = mats[id] || toyMaterial(kind, { vertexColors: true, keep: 1, kick: 0.4, ...(own ? { own: true } : {}) }); if (own) glow[own] = mats[id]; o.material = mats[id]; o.frustumCulled = false; o.receiveShadow = false; o.castShadow = part === 'Body'; if (f) { o.visible = false; (FACE[f[1]] = FACE[f[1]] || []).push(o); } else L[l].push(o); });
  let lod = -1; const setLod = (k) => { if (k === lod) return; lod = k; L.forEach((a, i) => { for (const o of a) o.visible = i === k; }); }; setLod(0);
  let face = '', want = 'happy', blink = 2; const setFace = (f) => { if (f === face || !FACE[f]) return; for (const k in FACE) for (const o of FACE[k]) o.visible = k === f; face = f; }; setFace('happy');

  // ---------- the clips, read by hand: every joint gets its place from the clip, and for a moment a little of the pose before it
  const bones = J.bones.map((n) => N[n]), clips = {}; for (const c of gltf.animations) clips[c.name] = { len: J.clips[c.name] ? J.clips[c.name].length : c.duration, tr: c.tracks.map((t) => { const [n, p] = t.name.split('.'); return { o: N[n], q: p === 'quaternion', p, f: t.createInterpolant() }; }).filter((t) => t.o && t.p !== 'scale') };
  const had = bones.map((b) => ({ q: b.quaternion.clone(), p: b.position.clone() })), _q = new Q4(), _p = new V3(), a = new V3(), b = new V3(); let fade = 0, from = '';
  const set = (name, t) => { for (const c of clips[name].tr) { const r = c.f.evaluate(t); if (c.q) c.o.quaternion.fromArray(r).normalize(); else c.o.position.fromArray(r); } };
  // where in the running clip his left foot is furthest in front: the run-up counts its steps from there
  let runAt = 0; { let best = -9; for (let i = 0; i < 24; i++) { const t = i / 24 * clips.run.len; set('run', t); root.updateMatrixWorld(true); const d = N.FootL.getWorldPosition(a).z - N.FootR.getWorldPosition(b).z; if (d > best) { best = d; runAt = t; } } }

  const palm = new V3(...J.hand.ball), one = (n, o) => N['Hand' + n].localToWorld(o.copy(palm));
  const R = { root, J, s, name: '', t: 0, bones: N, clips: J.clips, STRIDE: J.clips.run.speed * J.clips.run.length * s,
    // t in seconds (run: the phase of the stride in radians, a quarter turn = the left foot in front); k = Infinity takes the pose at once
    do(name, t, k, dt, air = null) { if (!clips[name]) name = 'idle'; const c = J.clips[name], C = clips[name];
      let u = name === 'run' ? runAt + (t / TAU - 0.25) * C.len : t; if (c.loop) u = ((u % C.len) + C.len) % C.len; else if (c.loopFrom != null && u > C.len) u = c.loopFrom + (u - c.loopFrom) % (C.len - c.loopFrom); else u = cl(u, 0, C.len - 1e-3);
      if (name !== R.name) { fade = k === Infinity || !R.name ? 0 : 1; bones.forEach((o, i) => { had[i].q.copy(o.quaternion); had[i].p.copy(o.position); }); from = R.name; } R.name = name; R.t = u; if (k === Infinity) fade = 0;
      set(name, u); if (fade > 0) { fade = Math.max(0, fade - dt / Math.max(0.05, 2.1 / k)); const w = sm(fade); if (w > 0) bones.forEach((o, i) => { o.quaternion.slerp(had[i].q, w); o.position.lerp(had[i].p, w); }); }
      want = c.face || 'happy'; if (c.sad != null && u > c.sad) want = 'sad'; if (c.happy != null && u > c.happy) want = 'happy'; if ((name === 'idle' || name === 'run') && R.mood) want = R.mood; root.position.y = air || 0; root.updateMatrixWorld(true); },
    mood: '', face(f) { R.mood = { happy: 'happy', focus: 'focus', oops: 'surprise', sad: 'sad' }[f] || ''; },
    // the middle of a ball in his glove: 'L', 'R', 'both'
    hand(side, out = new V3()) { if (side === 'both') { one('L', a); one('R', b); return out.copy(a).add(b).multiplyScalar(0.5); } return one(side, out); },
    top(out = new V3()) { return one('R', out); },
    // a dive: which clip, when the glove meets the ball, where the ball is then (he stands at 0, 0, 0 and looks along +z, L = to his own left)
    reach(kind, L) { const n = (kind === 'high' ? 'dive_high' : kind === 'low' ? 'dive_low' : 'dive_mid') + (L ? '_L' : '_R'), c = J.clips[n]; return { name: n, t: c.t, off: c.push, land: c.land, p: new V3(...c.ball_at).multiplyScalar(s), side: c.which === 'LR' ? 'both' : c.which }; },
    // the kick: where he stands behind the ball at the contact (the ball's middle from his feet)
    kickAt: { t: J.clips.kick_R.t, ball: new V3(...J.clips.kick_R.ball).multiplyScalar(s) },
    update(dt, t, cam) { blink -= dt; if (blink < -0.12) blink = 2.2 + 2.6 * Math.abs(Math.sin(t * 7.3)); setFace(blink < 0 && (want === 'happy' || want === 'focus') ? 'blink' : want);
      if (cam) { root.getWorldPosition(a); const tall = height / (2 * a.distanceTo(cam.position) * Math.tan(cam.fov * Math.PI / 360)); setLod(tall > (low ? 0.3 : 0.15) ? 0 : tall > 0.06 ? 1 : 2); } },
    get lod() { return lod; }, glow, mats, tris: J.triangles };
  void _q; void _p; void from; R.do('idle', 0, Infinity, 0); return R;
}
