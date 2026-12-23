// FOXINO, the new body for Tennis and Penalties (Blender A, 23 Dec 2026; built by blender/fox2). The same fox: smooth body, hands with fingers, real clothes and shoes.
// The bones are those of penalty/models/foxino-football.glb (same names, same parents, same rest), so every move file fits, plus three new ones under Head: EarL, EarR, Curl.
//   const fox = await loadFoxino({ THREE, toyMaterial, low, sport });      low: the light body (6,400 triangles instead of 17,000), sport: 'tennis' or 'ball'
//   fox.root, fox.body, fox.bones          he stands at y = 0 and looks along +z; 1.3 m from the floor to his ears at scale 1 (fox.tall)
//   fox.setKit('violet' | 'orange' | { shirt, trim, shorts, socks, boots } | null)      a missing colour (and null) = the clothes of the poster; a new kit costs nothing at all while drawing
//   fox.face(kind)                         the face is painted: only remembered. He blinks by himself; fox.blink() = now, fox.blink(0.6) = eyes shut for 0.6 s
//   fox.grip, fox.fingers                  tennis: the place of a racket in the new right hand and how its fingers close round it, in the form of the move files (head.grip, head.fingers); penalty/foxmoves.js takes them when they are there
//   fox.life = false                       his ears and his curl swing by themselves, after every move of his head; false = they stay as they are (somebody else moves them)
//   fox.apply(pose, k, dt)                 the old pose library (penalty/foxino.js: blankPose, POSES), as in penalty/foxino-glb.js; not together with a move player
import { GLTFLoader } from '/penalty/lib/GLTFLoader.js';
import { MeshoptDecoder } from '/adventures/lib/meshopt_decoder.module.js';

const VER = 2, at = (f) => new URL(f + '?v=' + VER, import.meta.url).href;
export const TALL = 1.3;
export const KITS = {
  tennis: { shirt: '#7436da', trim: '#fbf8ff', shorts: '#f8f5fe', socks: '#fbf8ff', boots: '#7a33da' }, ball: { shirt: '#ffc91c', trim: '#fdfaff', shorts: '#ff7d22', socks: '#7a35d8', boots: '#2c2e44' },
  violet: { shirt: '#7436da', trim: '#fbf8ff', shorts: '#f8f5fe', socks: '#fbf8ff', boots: '#7a33da' }, orange: { shirt: '#ff8a2c', trim: '#fdfaff', shorts: '#f8f5fe', socks: '#fbf8ff', boots: '#ff7d22' },
};
export const KIT_PARTS = ['shirt', 'trim', 'shorts', 'socks', 'boots'];
const PARTS = 'fur shirt trim shorts socks boots stripe bstripe band button tongue lining slining toe sole accent stud lace shoein strap dial ring'.split(' ');          // the same list in blender/fox2/fx_glb.py
// the right hand round a racket's handle (radius 27 mm at his tennis size): the handle's place in RightHand, and how far each finger closes, written like in the move files: axis + degrees at curl 1 (they hold at 0.72 .. 0.8)
const GRIP = [0.00115, 0.07512, 0.03323, -0.00705, 0.00075, -0.39512, 0.9186], FINGERS = {
  RightHandIndex1: [0.995, 0.0592, 0.081, 105.65], RightHandIndex2: [0.9981, -0.0417, -0.0447, 26.45], RightHandIndex3: [0.9981, -0.0418, -0.0455, 12.96], RightHandMiddle1: [0.9991, -0.0147, -0.0409, 22.53], RightHandMiddle2: [0.9999, 0.0109, -0.0075, 24.99], RightHandMiddle3: [0.9999, 0.011, -0.0077, 22.29],
  RightHandRing1: [0.9982, -0.0091, 0.0584, 84.77], RightHandRing2: [0.9979, 0.0056, 0.0644, 33.44], RightHandRing3: [0.9979, 0.0061, 0.0641, 23.57], RightHandPinky1: [0.9921, 0.0099, -0.125, 84.76], RightHandPinky2: [0.9904, -0.0056, -0.1379, 33.44], RightHandPinky3: [0.9904, -0.0055, -0.1379, 23.58],
  RightHandThumb1: [0.3445, -0.4604, 0.8182, 97.46], RightHandThumb2: [0.9038, -0.0921, 0.4179, 25.64], RightHandThumb3: [0.9038, -0.0923, 0.418, 54.72] };

// ---------- the files: each one is fetched once, a second Foxino shares the pictures
const FILES = new Map(), once = (k, f) => { if (!FILES.has(k)) FILES.set(k, f().catch((e) => { FILES.delete(k); throw e; })); return FILES.get(k); };
const bytes = (f) => once(f, async () => { const r = await fetch(at(f)); if (!r.ok) throw new Error('did not load: ' + f); return r.arrayBuffer(); });
const picture = (f) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('did not load: ' + f)); i.src = at(f); });
const faces = (THREE, low) => once(low ? 'low' : 'high', async () => {
  const [a, b] = await Promise.all([picture(low ? 'face-low.webp' : 'face.webp'), picture('shut.webp')]), c = document.createElement('canvas'); c.width = a.width; c.height = a.height; const g = c.getContext('2d'); g.drawImage(a, 0, 0); g.drawImage(b, 0, 0, a.width, a.height);          // (shut.webp: only the closed eyes, the rest is see-through)
  const set = (t) => { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true; return t; }; return { open: set(new THREE.Texture(a)), shut: set(new THREE.CanvasTexture(c)) };
});

// ---------- the clothes: five colours are given, the small parts follow them. The corners' shade lies in the model, so a colour is never flat
function colours(THREE, kit, ten) {
  const D = KITS[ten ? 'tennis' : 'ball'], K = (typeof kit === 'string' ? KITS[kit] : kit) || {}, C = {}, col = (c) => { const q = new THREE.Color(c); q.r = 0.012 + q.r * 0.96; q.g = 0.012 + q.g * 0.96; q.b = 0.012 + q.b * 0.96; return q; }; for (const p of KIT_PARTS) C[p] = col(K[p] || D[p]);
  const far = (a, b) => Math.abs(Math.sqrt(a.r) - Math.sqrt(b.r)) + Math.abs(Math.sqrt(a.g) - Math.sqrt(b.g)) + Math.abs(Math.sqrt(a.b) - Math.sqrt(b.b)) > 0.25, on = (base, ...L) => L.find((c) => far(c, base)) || L[0], dark = (c, k) => c.clone().multiplyScalar(k), cream = col('#fbf5ee'), sole = ten ? cream : on(C.boots, col('#ff8a2c'), cream);
  C.stripe = on(C.shorts, C.shirt, C.trim, C.boots); C.ring = on(C.socks, C.shirt, C.trim, C.boots); C.band = col('#fbf8ff'); C.bstripe = on(C.band, C.shirt, C.trim, C.boots, col('#6a2bd0')); C.button = on(C.shirt, C.trim, cream); C.tongue = dark(C.boots, 0.8); C.lining = dark(C.shirt, 0.72); C.slining = dark(C.shorts, 0.72);
  C.toe = C.accent = C.sole = C.stud = sole; C.lace = on(C.boots, col('#fffbf2'), C.shirt); C.shoein = dark(C.boots, ten ? 0.45 : 0.9); C.strap = col('#2cc09a'); C.dial = col('#1d1b30'); C.fur = new THREE.Color(1, 1, 1); return PARTS.map((p) => C[p]);
}

// ---------- the pose library of the first Foxino (joints that hang straight down at rest), as in penalty/foxino-glb.js
const BONE = { hips: 'Hips', spine: 'Spine', neck: 'Neck', head: 'Head', armL: 'LeftArm', elbowL: 'LeftForeArm', armR: 'RightArm', elbowR: 'RightForeArm', legL: 'LeftUpLeg', kneeL: 'LeftLeg', ankleL: 'LeftFoot', legR: 'RightUpLeg', kneeR: 'RightLeg', ankleR: 'RightFoot' };
const PARENT = { hips: null, spine: 'hips', neck: 'spine', head: 'neck', armL: 'spine', elbowL: 'armL', armR: 'spine', elbowR: 'armR', legL: 'hips', kneeL: 'legL', ankleL: 'kneeL', legR: 'hips', kneeR: 'legR', ankleR: 'kneeR' }, ORDER = Object.keys(PARENT);
function poser(THREE, fox, bones) {
  let S = null; const cur = { y: 0, tail: 0 }; for (const j of ORDER) cur[j] = [0, 0, 0]; fox.pose = cur;
  const start = () => {          // (measured once, from the rest: nobody who only uses move files pays for it)
    const all = [], rest = new Map(), tgt = new Map(), D = {}, R = {}, fix = {}, M = new THREE.Matrix4(), Q = () => new THREE.Quaternion(), V = (b) => new THREE.Vector3().setFromMatrixPosition(fox.restWorld.get(b)); bones.Hips.traverse((b) => { if (b.isBone) all.push(b); });
    for (const b of all) { rest.set(b, { local: fox.rest.get(b).clone(), world: Q().setFromRotationMatrix(M.extractRotation(fox.restWorld.get(b))) }); tgt.set(b, Q()); }
    for (const j of ORDER) { const b = bones[BONE[j]]; D[j] = Q(); R[j] = Q(); fix[j] = Q(); if (/^(arm|elbow|leg|knee)/.test(j)) fix[j].setFromUnitVectors(V(b.children.find((c) => c.isBone)).sub(V(b)).normalize(), new THREE.Vector3(0, -1, 0)); }
    return { all, rest, tgt, D, R, fix, of: new Map(ORDER.map((j) => [bones[BONE[j]], j])), e: new THREE.Euler(), q: Q(), i: Q(), I: Q() };
  };
  return (P, k, dt) => {
    S = S || start(); const { all, rest, tgt, D, R, fix, of, e, q, i, I } = S, a = k === Infinity ? 1 : 1 - Math.exp(-k * dt);
    for (const j of ORDER) for (let n = 0; n < 3; n++) cur[j][n] += (P[j][n] - cur[j][n]) * a; cur.y += (P.y - cur.y) * a; cur.tail += ((P.tail || 0) - cur.tail) * a; fox.body.position.y = cur.y;
    for (const j of ORDER) { const c = cur[j]; R[j].setFromEuler(e.set(c[0], c[1], c[2], j === 'armL' || j === 'armR' ? 'ZXY' : 'XYZ')); if (PARENT[j]) D[j].copy(D[PARENT[j]]).multiply(R[j]); else D[j].copy(R[j]); }
    for (const b of all) {
      const j = of.get(b), T = tgt.get(b), r = rest.get(b), p = tgt.get(b.parent);
      if (j === 'spine') T.copy(D.hips).multiply(q.copy(I).slerp(R.spine, 1 / 3)).multiply(r.world); else if (b === bones.Spine1) T.copy(D.hips).multiply(q.copy(I).slerp(R.spine, 2 / 3)).multiply(r.world); else if (b === bones.Spine2) T.copy(D.spine).multiply(r.world); else if (j) T.copy(D[j]).multiply(fix[j]).multiply(r.world); else T.copy(p || I).multiply(r.local);
      if (p) b.quaternion.copy(i.copy(p).invert().multiply(T)); else b.quaternion.copy(T);
    }
  };
}

// ---------- ears and curl: a point at the tip of each one hangs on a spring behind the head. It runs when the matrix of his head is made, so it follows any move, look or fall without a call
function swing(THREE, fox, bones) {
  const V = () => new THREE.Vector3(), H = bones.Head, L = [['EarL', [0.03, 0.115, -0.01], 27, 0.34], ['EarR', [-0.03, 0.115, -0.01], 27, 0.34], ['Curl', [0.02, 0.07, 0.03], 34, 0.30]].filter(([n]) => bones[n]).map(([n, t, w, most]) => ({ b: bones[n], rest: bones[n].quaternion.clone(), now: bones[n].quaternion.clone(), tip: new THREE.Vector3(...t), len: Math.hypot(...t), w, most, x: V(), v: V(), at: V(), d: V(), ax: V() })), m = new THREE.Matrix4(), q = new THREE.Quaternion(), rq = new THREE.Quaternion(), a = V(), up = H.updateMatrixWorld;
  let t0 = null, twitch = 3; fox.life = true; fox.clock = null;
  H.updateMatrixWorld = function (force) {
    if (fox.life && this.parent) {
      const t = fox.clock ? fox.clock() : performance.now() / 1000; let dt = t0 == null ? 1 : t - t0; if (dt < 0) dt = 1;
      if (dt > 0.003) {
        t0 = t; if (this.matrixAutoUpdate) this.updateMatrix(); m.multiplyMatrices(this.parent.matrixWorld, this.matrix); const size = Math.hypot(m.elements[0], m.elements[1], m.elements[2]) || 1; twitch -= dt; const tw = twitch < 0 ? Math.random() < 0.5 ? 0 : 1 : -1; if (twitch < 0) twitch = 3 + Math.random() * 6;
        L.forEach((e, i) => {
          // where the tip would be if the ear were stiff
          e.at.copy(e.tip).applyQuaternion(e.rest).add(e.b.position).applyMatrix4(m); if (dt > 0.12 || e.x.distanceToSquared(e.at) > (0.6 * size) ** 2) { e.x.copy(e.at); e.v.set(0, 0, 0); e.old = e.at.clone(); }
          const n = Math.min(6, Math.ceil(dt / 0.009)), h = dt / n, k = e.w * e.w, c = 2 * 0.3 * e.w; if (i === tw) e.v.addScaledVector(a.set(i ? -1 : 1, -0.2, -0.6).normalize(), 0.55 * size);
          a.copy(e.at).sub(e.old).divideScalar(dt); e.old.copy(e.at); const vx = a.x, vy = a.y, vz = a.z; e.d.copy(e.x).sub(e.at).addScaledVector(a, dt);          // (how far it is behind; it falls back while the head goes on)
          for (let s = 0; s < n; s++) { e.v.x += (-k * e.d.x - c * (e.v.x - vx)) * h; e.v.y += (-k * e.d.y - c * (e.v.y - vy)) * h; e.v.z += (-k * e.d.z - c * (e.v.z - vz)) * h; e.d.x += (e.v.x - vx) * h; e.d.y += (e.v.y - vy) * h; e.d.z += (e.v.z - vz) * h; }
          e.x.copy(e.at).add(e.d); m.decompose(a, q, e.ax); a.copy(e.d).applyQuaternion(q.multiply(rq.copy(e.rest)).invert()).divideScalar(size);          // in the ear's own directions
          e.ax.crossVectors(e.tip, a); const l = e.ax.length(), g = Math.min(e.most, l / (e.len * e.len)); if (l > 1e-7) e.now.copy(e.rest).multiply(q.setFromAxisAngle(e.ax.divideScalar(l), g)); else e.now.copy(e.rest);
        });
      }
      for (const e of L) e.b.quaternion.copy(e.now);          // (again at every call: a mover may have put all bones back to their rest)
    }
    return up.call(this, force);
  };
}

export async function loadFoxino({ THREE, toyMaterial, low = false, sport = 'tennis' } = {}) {
  const ten = sport !== 'ball', L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const [buf, F] = await Promise.all([bytes(`fox2-${ten ? 'tennis' : 'ball'}${low ? '-low' : ''}.glb`), faces(THREE, low)]), scene = (await L.parseAsync(buf.slice(0), '')).scene;
  const root = new THREE.Group(), body = new THREE.Group(), bones = {}, meshes = [], own = []; root.name = 'foxino'; body.name = 'body'; root.add(body); body.add(scene);
  scene.traverse((o) => { if (o.isBone) bones[o.name.replace(/^mixamorig:?/, '')] = o; else if (o.isSkinnedMesh) meshes.push(o); });
  // size and place exactly as in penalty/foxino-glb.js, so all bones lie where they lay
  scene.scale.setScalar(1.3006347580225346); scene.position.set(-0.11425783304337597, 0, -0.26152333485736184); root.updateMatrixWorld(true);
  const rest = new Map(), restWorld = new Map(); bones.Hips.traverse((b) => { if (b.isBone) { rest.set(b, b.quaternion.clone()); restWorld.set(b, b.matrixWorld.clone()); } });
  const mat = (kind, o) => (toyMaterial ? toyMaterial(kind, { vertexColors: true, own: true, kick: 0.5, ...o }) : new THREE.MeshLambertMaterial({ vertexColors: true, map: o.map || null }));
  for (const o of meshes) {
    const n = o.material.name, g = o.geometry; o.material = n === 'M_Fur' ? mat('plastic', { map: F.open, cap: 0.07, rim: 0.2 }) : n === 'M_Shoes' ? mat('plastic', { cap: 0.14, rim: 0.2 }) : mat('cloth', { rim: 0.2 }); own.push(o.material); o.name = n.replace('M_', 'Foxino'); o.castShadow = true; o.receiveShadow = false; o.frustumCulled = false;
    const c = g.attributes.color, m = c.count, shade = new Float32Array(m), part = new Uint8Array(m); for (let i = 0; i < m; i++) { shade[i] = Math.min(1, c.getX(i) * 1.18); part[i] = Math.round(c.getY(i) * 255 / 8); } o.userData = { shade, part }; g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(m * 3), 3));
  }
  const fur = meshes.find((o) => o.name === 'FoxinoFur');
  const fox = {
    root, body, bones, meshes, mesh: fur, rest, restWorld, expression: 'happy', tailAmp: 1, isGLB: true, isFox2: true, low, sport: ten ? 'tennis' : 'ball', tall: TALL, kit: null, grip: ten ? GRIP : null, fingers: ten ? FINGERS : null,
    face(kind) { fox.expression = kind; }, update() {}, foot: (side, out) => bones[side === 'L' ? 'LeftFoot' : 'RightFoot'].getWorldPosition(out),
    // the clothes: the colours are written into the points of the model
    setKit(kit) {
      const C = colours(THREE, kit, ten); fox.kit = kit || null;
      for (const o of meshes) { const a = o.geometry.attributes.color, { shade, part } = o.userData, d = a.array; for (let i = 0; i < part.length; i++) { const c = C[part[i]] || C[0], s = shade[i]; d[3 * i] = c.r * (0.42 + 0.58 * s); d[3 * i + 1] = c.g * (0.30 + 0.70 * s); d[3 * i + 2] = c.b * (0.62 + 0.38 * s); } a.needsUpdate = true; }
      return true;
    },
    blink(s = 0.13) { shut = now() + s; }, dispose() { for (const o of meshes) o.geometry.dispose(); for (const m of own) m.dispose(); },
  };
  // the blink: the other picture for a moment (both are on the graphics chip from the first frame on)
  const now = () => (fox.clock ? fox.clock() : performance.now() / 1000); let shut = 0, next = now() + 1 + Math.random() * 3, both = false;
  fur.onBeforeRender = (r, s, c, g, m) => { if (!m.map) return; if (!both) { both = true; r.initTexture(F.shut); r.initTexture(F.open); } const t = now(); if (t > next + 1) next = t + 0.6 + Math.random() * 2; /* (not drawn for a while: no blink in the first picture) */ if (t > next || next - t > 9) { shut = t + 0.13; next = t + (Math.random() < 0.18 ? 0.3 : 2.2 + Math.random() * 3.6); } m.map = t < shut ? F.shut : F.open; };
  fox.apply = poser(THREE, fox, bones); swing(THREE, fox, bones); fox.setKit(null); return fox;
}
