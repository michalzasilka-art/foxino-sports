// FUTURE KIT · the GRUMPY CLOCKWORK (Blender D, 24 Dec 2026; taken over unchanged from blender/tf-d/look/grump.js)
// THE GRUMPY CLOCKWORK (models/clock.glb), how one moves him. No imports: grump(THREE, scene) takes the loaded (and fitted) scene.
//   const G = grump(THREE, gltf.scene);  G.root = him (feet on y 0, looks to +z) · G.wheels = [small, middle, big] loose wheels, their upper side is y 0
//   G.far(0 | 1 | 2)            which distance is drawn
//   G.time(h, m)                the hands of the clock (they are his moustache): G.time(8, 20) hangs down, G.time(9, 15) is wide and straight. Any number works. Between a quarter past and a quarter to nothing of the long hand covers the eyes: G.time(3, 47.5)
//   G.feel(name)                puts him into one of FEEL at once · G.feel(name, k) goes k (0 … 1) of the way from where he is: call it in every picture with k = 1 - exp(-dt * 6)
//   G.feel('ask', k)            while the two set the time: he stands straight, his wheel is level, mouth shut, brows up, his eyes look away from the long hand. It does not touch the time
//   G.p                         all numbers of the pose (see BASE); change them as you like, then G.set()
//   G.set()                     puts every joint where the numbers say, bends the arms and stretches the legs. Once in every picture, after everything else
//   G.at(3)                     the place of the figure 3 in the world · G.hand('L') the middle of his palm · G.spot('throw') before the belly door · G.spot('deck') the wheel round his waist
const RAD = Math.PI / 180;
// the numbers of a pose. Degrees and metres; L = his left (right in the picture)
export const BASE = {
  x: 0, y: 0, z: 0, yaw: 0, lean: 0, roll: 0,                        // the hips: moved, turned, bent forward, to the side (the feet stay)
  nod: 0, tilt: 0, turn: 0, neck: 0,                                 // the head: nods down, falls to his left, turns, neck longer by … metres
  h: 8, m: 20,                                                       // the time
  look: [0, 0], cross: 0, pupil: [1, 1],                             // eyes: right in the picture and up (-1 … 1); cross = both to the nose; size of the two pupils (his left, his right)
  watch: 0,                                                          // 1 = the eyes keep away from the long hand by themselves: up and to the other side
  lid: [0.25, 0.25], low: [0, 0], slant: 0,                          // upper lids shut (0 … 1), lower lids up (0 … 1), slant of the lids (+ = angry)
  brow: [0, 0], browA: [0, 0],                                       // brows up by … metres; + degrees = angry (low in the middle)
  bell: [0, 0], ham: 0,                                              // bells hang out by … degrees, hammer to the side
  door: 0, bird: 0, wing: -50,                                       // belly door open (0 … 1), the bird comes out by … metres (up to 2.2), his wing (degrees, -50 hangs, 70 up): he waves with p.wing = 40 + 32 * Math.sin(t * 9)
  skirt: 0, cog: 0, key: 0, stars: 0, swirl: 0,                      // turns of the wheels, degrees
  smile: 0, tongue: 0, tongueA: 0, dizzy: 0,                         // smile and tongue 0 … 1 (0 = gone), dizzy 1 = spirals in place of pupils, and stars
  handL: [5.5, 3.9, 1.0], handR: [-5.5, 3.9, 1.0],                   // the wrists, from the ground between his feet
  aimL: [0.35, -1, 0.25], aimR: [-0.35, -1, 0.25],                   // where the fingers point
  palmL: [-0.9, 0, 0.4], palmR: [0.9, 0, 0.4],                       // where the palms look
  curlL: 0.2, curlR: 0.2, pointL: 0.15, pointR: 0.15, thumbL: 0, thumbR: 0,   // fingers shut (0 open … 1 fist); the pointing finger on its own; thumb folded in
  bowL: 1, bowR: 1,                                                  // how far the arms swing out on their way (metres)
  footL: [1.72, 0, 0.12], footR: [-1.72, 0, 0.12], toeL: 0, toeR: 0, outL: 12, outR: 12,   // the feet: place, toe up (degrees), turned out
};
export const FEEL = {
  // half past six: moustache, bells and arms hang, he sleeps standing
  sleepy: { h: 7, m: 25, nod: 13, tilt: 9, lean: 5, roll: 2, lid: [0.86, 0.80], low: [0.15, 0.15], slant: -10, look: [0, -0.6], brow: [-0.10, -0.02], browA: [-14, -12], bell: [44, 36], ham: 24, handL: [4.9, 2.05, 1.5], handR: [-5.1, 1.75, 1.3], aimL: [0.1, -1, 0.25], aimR: [-0.1, -1, 0.3], curlL: 0.35, curlR: 0.42, pointL: 0.3, pointR: 0.35, neck: -0.15 },
  // twenty past eight: fists in his sides
  grumpy: { h: 8, m: 20, nod: 7, lean: 4, lid: [0.42, 0.42], low: [0.22, 0.22], slant: 20, look: [0, -0.35], brow: [-0.26, -0.26], browA: [24, 24], bell: [-7, -7], handL: [4.35, 5.0, 1.3], handR: [-4.35, 5.0, 1.3], aimL: [-1, -0.35, 0.25], aimR: [1, -0.35, 0.25], palmL: [-0.2, 0.4, -1], palmR: [0.2, 0.4, -1], curlL: 1, curlR: 1, pointL: 1, pointR: 1, thumbL: 0.4, thumbR: 0.4, bowL: 2.6, bowR: 2.6, outL: 20, outR: 20 },
  // the first five seconds: he bends over the two
  scary: { h: 8, m: 20, z: 0.4, nod: 15, lean: 13, neck: 0.15, lid: [0.40, 0.40], low: [0.28, 0.28], slant: 24, look: [0, -0.9], pupil: [0.62, 0.62], brow: [-0.28, -0.28], browA: [28, 28], bell: [-12, -12], handL: [6.1, 9.3, 3.4], handR: [-6.1, 9.3, 3.4], aimL: [-0.12, 0.86, 0.5], aimR: [0.12, 0.86, 0.5], palmL: [-0.2, -0.5, 0.85], palmR: [0.2, -0.5, 0.85], curlL: 0.36, curlR: 0.36, pointL: 0.28, pointR: 0.28, bowL: 2.6, bowR: 2.6, outL: 22, outR: 22, footL: [2.0, 0, 0.3], footR: [-2.0, 0, 0.0] },
  dizzy: { h: 4, m: 52, nod: -4, tilt: -14, lean: -3, roll: 6, x: 0.3, lid: [0.05, 0.30], low: [0, 0.1], brow: [0.12, 0.0], browA: [-14, 8], bell: [30, -12], ham: -30, dizzy: 1, swirl: 40, handL: [6.6, 7.2, 1.6], handR: [-6.3, 5.6, 2.0], aimL: [0.8, 0.5, 0.2], aimR: [-0.7, -0.4, 0.5], palmL: [0.2, -1, 0.3], palmR: [0.3, -0.8, 0.6], curlL: 0.05, curlR: 0.12, pointL: 0, pointR: 0, bowL: -0.8, bowR: 1.2, footL: [2.1, 0.0, 0.5], footR: [-1.35, 0, -0.1], toeL: 14, outR: 28, tongue: 0, door: 0.35 },
  silly: { h: 7, m: 14, nod: -3, tilt: 12, turn: -7, roll: -4, lid: [0.0, 0.34], low: [0, 0.18], cross: 0.75, look: [0, 0.1], pupil: [1.25, 0.72], brow: [0.16, -0.10], browA: [-10, 12], bell: [52, -10], ham: 34, smile: 1, tongue: 1, tongueA: 14, door: 1, bird: 2.0, wing: 20, handL: [5.0, 9.4, 1.5], handR: [-5.9, 7.4, 2.0], aimL: [0.25, 1, 0.2], aimR: [-0.5, 1, 0.3], palmL: [-0.1, 0.1, 1], palmR: [0.1, 0.1, 1], curlL: 0, curlR: 0, pointL: -0.05, pointR: 0, bowL: 2.0, bowR: 1.4, footL: [1.9, 0, 0.1], footR: [-1.55, 0, 0.4], toeR: 22 },
  // quarter past nine: a wide straight moustache under free eyes. One foot in the air: he dances
  happy: { h: 9, m: 15, y: 0.15, nod: -6, tilt: -5, roll: 3, neck: 0.18, lid: [0.02, 0.02], low: [0.40, 0.40], look: [0, -0.1], pupil: [1.18, 1.18], brow: [0.12, 0.12], browA: [-11, -11], bell: [14, 14], ham: -18, smile: 1, door: 1, bird: 1.7, wing: 62, skirt: 11, handL: [6.2, 10.0, 1.2], handR: [-6.2, 9.3, 1.5], aimL: [0.45, 1, 0.1], aimR: [-0.45, 1, 0.1], palmL: [-0.2, 0, 1], palmR: [0.2, 0, 1], curlL: 0.04, curlR: 0.04, pointL: 0, pointR: 0, thumbL: -0.2, thumbR: -0.2, bowL: 1.8, bowR: 1.8, footL: [2.35, 0.75, 0.7], toeL: 26, outL: 26, footR: [-1.55, 0, 0.1] },
};

// (with the others above) while the players set the clock: no time here, G.time() stays
FEEL.ask = { watch: 1, lid: [0.05, 0.05], low: [0, 0], look: [0, 0], pupil: [0.86, 0.86], brow: [0.09, 0.09], browA: [-7, -7], bell: [6, 6], neck: 0.05, handL: [5.5, 4.3, 0.7], handR: [-5.5, 4.3, 0.7], aimL: [0.3, -1, 0.3], aimR: [-0.3, -1, 0.3], palmL: [-0.8, 0, 0.6], palmR: [0.8, 0, 0.6], curlL: 0.3, curlR: 0.3, pointL: 0.22, pointR: 0.22, bowL: 1.5, bowR: 1.5 };

export function grump(THREE, scene) {
  const V = (x, y, z) => new THREE.Vector3(x, y, z), root = scene.getObjectByName('Grump'), N = {}, rest = {}, q0 = new THREE.Quaternion(), hx = V(0, 0, 0), hy = V(0, 0, 0), hz = V(0, 0, 0), X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1), a = V(0, 0, 0), b = V(0, 0, 0), m4 = new THREE.Matrix4(), inv = new THREE.Matrix4(), eu = new THREE.Euler(0, 0, 0, 'YXZ');
  root.traverse((o) => { if (o.name) { N[o.name] = o; rest[o.name] = { p: o.position.clone(), q: o.quaternion.clone() }; } }); root.updateMatrixWorld(true);
  const p = JSON.parse(JSON.stringify(BASE)); let lod = 0;
  // the springs: straight along +y in the file, here every corner goes along a soft line from the shoulder to the wrist
  const L0 = 4.2, D = 36, M = 28, springs = {}, dense = new Float32Array((D + 1) * 3), len = new Float32Array(D + 1), fc = new Float32Array((M + 2) * 3), fx = new Float32Array((M + 2) * 3), ft = new Float32Array((M + 2) * 3), fz = new Float32Array((M + 2) * 3);
  for (const k of ['L', 'R']) for (let d = 0; d < 3; d++) { const n = N[`arm${k}_${d}`]; if (!n) continue; const L = []; n.traverse((o) => o.isMesh && L.push(o)); inv.copy(N['arm' + k].matrixWorld).invert();
    springs[k + d] = L.map((o) => { const g = o.geometry.clone(), P = g.attributes.position, A = g.attributes.normal, m = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), nm = new THREE.Matrix3().getNormalMatrix(m), c = P.count, at = new Float32Array(c * 3), no = new Float32Array(c * 3), ix = new Uint16Array(c), fr = new Float32Array(c);
      for (let i = 0; i < c; i++) { a.fromBufferAttribute(P, i).applyMatrix4(m).toArray(at, i * 3); const t = Math.min(1, Math.max(0, a.y / L0)) * M; ix[i] = Math.min(M - 1, Math.floor(t)) * 3; fr[i] = t - ix[i] / 3; a.fromBufferAttribute(A, i).applyMatrix3(nm).normalize().toArray(no, i * 3); }
      const pos = new THREE.BufferAttribute(at.slice(), 3), nor = new THREE.BufferAttribute(no.slice(), 3); pos.setUsage(THREE.DynamicDrawUsage); nor.setUsage(THREE.DynamicDrawUsage); g.setAttribute('position', pos); g.setAttribute('normal', nor); g.boundingBox = null; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 6, 0), 14); o.geometry = g; o.frustumCulled = false; for (let u = o; u !== N['arm' + k]; u = u.parent) { u.position.set(0, 0, 0); u.quaternion.identity(); u.scale.set(1, 1, 1); } return { pos, nor, at, no, ix, fr }; });
  }
  const P1 = V(0, 0, 0), P2 = V(0, 0, 0), T = V(0, 0, 0), U = V(0, 0, 0), W = V(0, 0, 0);
  function bend(k, A, B, dir, bow) {      // A = shoulder, B = wrist, all in the space of root
    const s = k === 'L' ? 1 : -1, far = A.distanceTo(B); P1.set(A.x + s * (0.9 + bow * 0.9), A.y - 0.15 * far, A.z + 0.1 * far); P2.copy(B).addScaledVector(dir, -(0.35 + 0.22 * far)); P2.x += s * bow * 0.5;
    for (let i = 0; i <= D; i++) { const t = i / D, u = 1 - t, q = u * u * u, e = 3 * u * u * t, f = 3 * u * t * t, g = t * t * t, j = i * 3; dense[j] = A.x * q + P1.x * e + P2.x * f + B.x * g; dense[j + 1] = A.y * q + P1.y * e + P2.y * f + B.y * g; dense[j + 2] = A.z * q + P1.z * e + P2.z * f + B.z * g; if (i) len[i] = len[i - 1] + Math.hypot(dense[j] - dense[j - 3], dense[j + 1] - dense[j - 2], dense[j + 2] - dense[j - 1]); }
    for (let i = 0, d = 0; i <= M; i++) { const w = len[D] * i / M; while (d < D - 1 && len[d + 1] < w) d++; const e = (w - len[d]) / Math.max(1e-6, len[d + 1] - len[d]); for (let o = 0; o < 3; o++) fc[i * 3 + o] = dense[d * 3 + o] + (dense[d * 3 + 3 + o] - dense[d * 3 + o]) * e; }      // even steps: the turns of the spring stay evenly wide
    for (let i = 0; i <= M; i++) { const h = Math.min(M, i + 1) * 3, l = Math.max(0, i - 1) * 3, j = i * 3; T.set(fc[h] - fc[l], fc[h + 1] - fc[l + 1], fc[h + 2] - fc[l + 2]).normalize(); if (!i) U.set(0, 0, 1).cross(T).normalize(); U.addScaledVector(T, -U.dot(T)).normalize(); W.crossVectors(U, T); T.toArray(ft, j); U.toArray(fx, j); W.toArray(fz, j); }
    for (const { pos, nor, at, no, ix, fr } of springs[k + lod] || []) { const P = pos.array, G = nor.array;
      for (let v = 0, j = 0; v < ix.length; v++, j += 3) { const i = ix[v], e = fr[v], x = at[j], z = at[j + 2], nx = no[j], ny = no[j + 1], nz = no[j + 2]; for (let o = 0; o < 3; o++) { const a0 = i + o, b0 = a0 + 3, X_ = fx[a0] + (fx[b0] - fx[a0]) * e, Z_ = fz[a0] + (fz[b0] - fz[a0]) * e; P[j + o] = fc[a0] + (fc[b0] - fc[a0]) * e + X_ * x + Z_ * z; G[j + o] = X_ * nx + (ft[a0] + (ft[b0] - ft[a0]) * e) * ny + Z_ * nz; } }
      pos.needsUpdate = nor.needsUpdate = true; }
  }
  const put = (n, ax, deg) => N[n].quaternion.copy(rest[n].q).multiply(q0.setFromAxisAngle(ax, deg * RAD)), show = (n, v) => { if (N[n]) N[n].visible = v; };
  const G = { root, p, wheels: [1, 2, 3].map((i) => scene.getObjectByName('Wheel' + i)),
    far(d) { lod = d; scene.traverse((o) => { const m = /^(?!at_)[A-Za-z]+[123]?_([012])$/.exec(o.name); if (m) o.visible = +m[1] === d; }); return G; },
    time(h, m) { p.h = h; p.m = m; return G; },
    feel(name, k = 1) { const T = { ...BASE, ...FEEL[name] }; for (const n in T) { if (n === 'skirt' || n === 'cog' || n === 'key' || n === 'swirl' || ((n === 'h' || n === 'm') && !('h' in FEEL[name]))) continue; if (Array.isArray(T[n])) p[n] = T[n].map((v, i) => p[n][i] + (v - p[n][i]) * k); else p[n] += (T[n] - p[n]) * k; } if (k === 1) { p.skirt = T.skirt; p.swirl = T.swirl; } return G; },
    at(i) { return N['at_' + i].getWorldPosition(V(0, 0, 0)); }, spot(n) { return N[n].getWorldPosition(V(0, 0, 0)); }, hand(k) { return N['hand' + k].localToWorld(V(0, 0.9, 0.3)); }, joint: (n) => N[n],
    set() {
      const P = (n, x, y, z) => N[n].position.set(rest[n].p.x + x, rest[n].p.y + y, rest[n].p.z + z), E = (n, x, y, z) => N[n].quaternion.setFromEuler(eu.set(x * RAD, y * RAD, z * RAD, 'YXZ'));
      P('hips', p.x, p.y, p.z); E('hips', p.lean, p.yaw, -p.roll); P('head', 0, p.neck, 0); E('head', p.nod, p.turn, -p.tilt); N.neck.scale.y = 1 + p.neck; E('neck', p.nod * 0.5, 0, -p.tilt * 0.5);
      E('skirt', 0, p.skirt, 0); E('cog', 0, 0, p.cog); E('key', 0, 0, p.key); put('hour', Z, -(p.h * 30 + p.m * 0.5)); put('minute', Z, -p.m * 6);
      const w = p.watch, wa = p.m * 6 * RAD, lx = p.look[0] * (1 - w) - Math.sin(wa) * 0.75 * w, ly = p.look[1] * (1 - w) + 0.8 * w;
      ['L', 'R'].forEach((k, i) => { const s = i ? -1 : 1, d = p.dizzy > 0.5, z = p.pupil[i]; show('pupil' + k, !d); show('swirl' + k, d); E('pupil' + k, -ly * 24, lx * 26 - s * p.cross * 24, 0); N['pupil' + k].scale.set(z, z, 1 + 0.16 * (1 - z)); E('swirl' + k, 0, 0, s * p.swirl);
        N['lidT' + k].quaternion.setFromAxisAngle(Z, s * p.slant * RAD).multiply(q0.setFromAxisAngle(X, (-56 + 74 * p.lid[i]) * RAD)); N['lidB' + k].quaternion.setFromAxisAngle(Z, s * p.slant * 0.3 * RAD).multiply(q0.setFromAxisAngle(X, (58 - 44 * p.low[i]) * RAD));
        P('brow' + k, 0, p.brow[i], 0); E('brow' + k, 0, 0, s * p.browA[i]); put('bell' + k, Z, -s * p.bell[i]); put('door' + k, Y, s * p.door * 118); });
      put('hammer', Z, -p.ham); P('cuckoo', 0, 0.12 * p.bird, p.bird); show('cuckoo', p.door > 0.02); E('wing', 0, 0, p.wing);
      show('smile', p.smile > 0.03); N.smile.scale.set(0.6 + 0.4 * p.smile, Math.max(0.05, p.smile), 1); show('tongue', p.tongue > 0.03); N.tongue.scale.set(1, Math.max(0.05, p.tongue), 1); E('tongue', 0, 0, p.tongueA); show('stars', p.dizzy > 0.5); E('stars', 0, p.stars, 0);
      root.updateMatrixWorld(true); inv.copy(root.matrixWorld).invert();
      for (const k of ['L', 'R']) { const s = k === 'L' ? 1 : -1, n = N['hand' + k], cu = p['curl' + k], po = p['point' + k], th = p['thumb' + k];
        hy.set(...p['aim' + k]).normalize(); hz.set(...p['palm' + k]); hz.addScaledVector(hy, -hz.dot(hy)).normalize(); hx.crossVectors(hy, hz); n.position.set(...p['hand' + k]); n.quaternion.setFromRotationMatrix(m4.makeBasis(hx, hy, hz));
        E('fingers' + k, 6 + 82 * cu, 0, 0); E('fingersTip' + k, 10 + 88 * cu, 0, 0); E('index' + k, 3 + 85 * po, 0, 0); E('indexTip' + k, 8 + 90 * po, 0, 0); E('thumb' + k, 34 * th, -s * 40 * th, -s * 26 * th);
        N['shoulder' + k].getWorldPosition(a).applyMatrix4(inv); b.copy(n.position).addScaledVector(hy, -0.05); N['arm' + k].position.set(0, 0, 0); N['arm' + k].quaternion.identity(); bend(k, a, b, hy, p['bow' + k]);
        // legs: from the hip to the ankle, as long as it takes
        const f = N['foot' + k], l = N['leg' + k]; f.position.set(...p['foot' + k]); f.quaternion.setFromAxisAngle(Y, s * p['out' + k] * RAD).multiply(q0.setFromAxisAngle(X, -p['toe' + k] * RAD)); f.updateMatrixWorld(true); b.set(0, 0.92, 0).applyMatrix4(f.matrixWorld); N.hips.worldToLocal(b).sub(l.position); l.scale.y = b.length() / 0.89; l.quaternion.setFromUnitVectors(Y, b.normalize()); }
      root.updateMatrixWorld(true); return G;
    } };
  // no shadows of the face on the dial: they would look like more hands
  for (const n of ['hour', 'minute', 'browL', 'browR', 'lidTL', 'lidTR', 'lidBL', 'lidBR', 'smile', 'tongue', 'stars', 'swirlL', 'swirlR', 'pupilL', 'pupilR']) N[n].traverse((o) => { if (o.isMesh) { o.castShadow = false; o.userData.sh = 1; } });
  return G.far(0).feel('grumpy').set();
}
