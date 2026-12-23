// PENALTY STAR, the new look: Rob the Robot (23 Dec 2026, C2). Model and clips: Blender C, sports/models/rob2/rob.glb + rob.json.
// The same handle as Foxino's: R.do('dive_high_L', t, k, dt, air) puts him into that clip at that second. His clips keep the feet's middle at 0, 0, 0; the game moves R.root.
import * as THREE from './lib/three.module.min.js';
import { GLTFLoader } from './lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';
import { toyMaterial } from '/sports/toy/toykit.js?v=4';
import { makeBody } from './pk2body.js?v=1';

const DIR = '/sports/models/rob2/', V3 = THREE.Vector3, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const KIND = { M_ToyShiny: 'shiny', M_ToyMetal: 'metal', M_Toy: 'plastic', M_ToyCloth: 'cloth', M_ToyGlow: 'glow' };
export const ROB_V = 4;

// his newer moves (Blender E: blender/rob/rob_ball3.py -> models/pk2/rob-ball3.bin), the same small file as in Tennis: the joints in the order of `order`, three places (hips, wrists) and small quaternions, 30 pictures a second
const Q15 = 32767 / Math.SQRT1_2 * 0.999, _a = [0, 0, 0, 0], _b = [0, 0, 0, 0];
async function newMoves(url) {
  const r = await fetch(url); if (!r.ok) throw new Error('moves did not load: ' + url); const b = await r.arrayBuffer(), D = new DataView(b), n = D.getUint32(4, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, n))), base = 8 + n, N = H.bones.length;
  const quat = (o, q) => { const a = D.getInt16(o, true), b = D.getInt16(o + 2, true), c = D.getInt16(o + 4, true), k = (a & 1) + 2 * (b & 1), x = (a & ~1) / Q15, y = (b & ~1) / Q15, z = c / Q15; let i = 0; for (let j = 0; j < 4; j++) q[j] = j === k ? Math.sqrt(Math.max(0, 1 - x * x - y * y - z * z)) : i === 0 ? (i++, x) : i === 1 ? (i++, y) : z; return q; };
  return { H, read(m, t, o) { const last = m.n - 1; let x = t / m.T * last; x = m.loop ? ((x % last) + last) % last : cl(x, 0, last); const f = Math.min(Math.floor(x + 1e-6), last - 1), u = x - f, a = base + m.at + f * H.step, c = a + H.step; for (let k = 0; k < 9; k++) o.p[k] = (D.getInt16(a + 2 * k, true) * (1 - u) + D.getInt16(c + 2 * k, true) * u) / 8192;
    for (let i = 0; i < N; i++) { const p = quat(a + 18 + 6 * i, _a), q = quat(c + 18 + 6 * i, _b), s = p[0] * q[0] + p[1] * q[1] + p[2] * q[2] + p[3] * q[3] < 0 ? -u : u; let l = 0; for (let k = 0; k < 4; k++) { const v = o.q[4 * i + k] = p[k] * (1 - u) + q[k] * s; l += v * v; } l = 1 / Math.sqrt(l); for (let k = 0; k < 4; k++) o.q[4 * i + k] *= l; } return o; } };
}
const WAIT = /^(ready|wait|idle)$/, FREE = /dive|miss|jump|up_|sad|oops/, ON = /^(runup|kick_R|dive|miss|jump|catch)/, SOFT = { go: 0.2, runup: 0.1, kick_R: 0.1, set: 0.16 };

export async function makeRobot(E, { height = 1.7, low = false } = {}) {
  const [J, NEW, gltf] = await Promise.all([fetch(`${DIR}rob.json?v=${ROB_V}`).then((r) => r.json()), newMoves('/penalty/models/pk2/rob-ball3.bin?v=1'), new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(`${DIR}rob.glb?v=${ROB_V}`)]);
  const root = new THREE.Group(), s = height / J.size.head_top; root.name = 'rob'; root.add(gltf.scene); root.scale.setScalar(s); E.scene.add(root);
  // ---------- parts: three levels of detail, six faces, the toy material (kick: he is not darkened with the stadium)
  const N = {}, L = [[], [], []], FACE = {}, mats = {}, glow = {}; gltf.scene.traverse((o) => { if (o.name) N[o.name] = o; });
  const partOf = (o) => { for (let p = o; p && p !== root; p = p.parent) if (/^(Body|Screen|Hatch|Heart|Face)/.test(p.name)) return p.name; return ''; };
  gltf.scene.traverse((o) => { if (!o.isMesh) return; const n = partOf(o), f = n.match(/^Face_([a-z]+)/), l = +(n.match(/_LOD(\d)/) || [0, 0])[1], part = n.replace(/_LOD\d.*/, '').replace(/_\d+$/, ''), kind = KIND[o.material.name] || 'plastic', own = part === 'Hatch' || part === 'Heart' ? part : '', id = kind + own;
    mats[id] = mats[id] || toyMaterial(kind, { vertexColors: true, keep: 1, kick: 0.4, ...(own ? { own: true } : {}) }); if (own) glow[own] = mats[id]; o.material = mats[id]; o.frustumCulled = false; o.receiveShadow = false; o.castShadow = part === 'Body'; if (f) { o.visible = false; (FACE[f[1]] = FACE[f[1]] || []).push(o); } else L[l].push(o); });
  let lod = -1; const setLod = (k) => { if (k === lod) return; lod = k; L.forEach((a, i) => { for (const o of a) o.visible = i === k; }); }; setLod(0);
  let face = '', want = 'happy', blink = 2; const setFace = (f) => { if (f === face || !FACE[f]) return; for (const k in FACE) for (const o of FACE[k]) o.visible = k === f; face = f; }; setFace('happy');

  // ---------- the clips, read by hand: every joint has its row; a newer move takes the place of the clip of the same name (pk2body.js puts them on his bones)
  const order = NEW.H.bones, bones = order.map((n) => N[n]), rest = bones.map((o) => [o.quaternion.toArray(), o.position.toArray()]), clips = {}, a = new V3(), b = new V3();
  for (const c of gltf.animations) { const row = bones.map(() => [null, null]); for (const t of c.tracks) { const [n, p] = t.name.split('.'), i = order.indexOf(n); if (i >= 0 && p !== 'scale') row[i][p === 'quaternion' ? 0 : 1] = t.createInterpolant(); } clips[c.name] = { len: J.clips[c.name] ? J.clips[c.name].length : c.duration, row }; }
  for (const [n, m] of Object.entries(NEW.H.moves)) { clips[n] = { len: m.T, m }; J.clips[n] = { face: m.face || 'focus', ...m, length: m.T, loop: !!m.loop }; }
  const read = (n, t, o) => { const c = clips[n]; if (c.m) return NEW.read(c.m, t, o); t = J.clips[n].loop ? ((t % c.len) + c.len) % c.len : cl(t, 0, c.len - 1e-3); for (let i = 0; i < bones.length; i++) { const [q, p] = c.row[i], x = q ? q.evaluate(t) : rest[i][0]; for (let k = 0; k < 4; k++) o.q[4 * i + k] = x[k]; if (i < 3) { const y = p ? p.evaluate(t) : rest[i][1]; for (let k = 0; k < 3; k++) o.p[3 * i + k] = y[k]; } } return o; };
  const put = (o) => { for (let i = 0; i < bones.length; i++) { const j = 4 * i, x = o.q[j], y = o.q[j + 1], z = o.q[j + 2], w = o.q[j + 3], l = 1 / Math.sqrt(x * x + y * y + z * z + w * w); bones[i].quaternion.set(x * l, y * l, z * l, w * l); if (i < 3) bones[i].position.fromArray(o.p, 3 * i); } };
  put(read('idle', 0, { q: new Float32Array(bones.length * 4), p: new Float32Array(9) })); root.updateMatrixWorld(true); const ix = (n) => order.indexOf(n), leg = (q) => { const f = N['Foot' + q], w = f.getWorldPosition(new V3()); return [ix('Thigh' + q), ix('Shin' + q), ix('Foot' + q), f.worldToLocal(w.add(new V3(0, 0, 0.07)).setY(0))]; };
  const Y = makeBody({ root, model: gltf.scene, seed: 5, bones, places: 3, more: 0, read, put, spine: [ix('Spine'), ix('Chest')], neck: ix('Neck'), head: ix('Head'), legs: [leg('L'), leg('R')], sole: 0 });

  const palm = new V3(...J.hand.ball), one = (n, o) => N['Hand' + n].localToWorld(o.copy(palm));
  const R = { root, J, s, name: '', t: 0, bones: N, clips: J.clips, body: Y, rdt: null, look: null,
    // t in seconds; k = Infinity: another scene, he is in that pose at once; air = height in a dive
    do(name, t, k, dt, air = null) { if (!clips[name]) name = 'idle'; if (name === 'win') t *= 0.66; const c = J.clips[name], len = clips[name].len; let u = t; if (!c.loop && c.loopFrom != null && u > len) u = c.loopFrom + (u - c.loopFrom) % (len - c.loopFrom); else if (!c.loop) u = cl(u, 0, len - 1e-3);
      R.name = name; R.t = c.loop ? ((u % len) + len) % len : u; root.position.y = air || 0; const flies = /dive|miss|jump|catch|up_/.test(name), wait = WAIT.test(name);
      Y.show(name, u, dt, { rdt: R.rdt, cut: k === Infinity, again: R.again, wait, loop: c.loop || c.loopFrom != null, free: FREE.test(name) && u > 0.1, on: ON.test(name), soft: SOFT[name] || (flies ? 0.12 : 0.26), hit: name === 'hold' ? null : c.t, hands: name === 'hold', still: flies ? 0 : 1, hold: wait ? (name === 'idle' ? 0.8 : 0.45) : !c.loop && t > len - 0.1 ? 0.7 : 0, look: R.look }); R.again = false;
      want = c.face || 'happy'; if (c.sad != null && R.t > c.sad) want = 'sad'; if (c.happy != null && R.t > c.happy) want = 'happy'; if (/^(idle|wait|go|runup)$/.test(name) && R.mood) want = R.mood; },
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
  R.do('idle', 0, Infinity, 0); return R;
}
