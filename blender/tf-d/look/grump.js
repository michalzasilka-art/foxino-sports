// THE GRUMPY CLOCKWORK (models/clock.glb), how one moves him. No imports: grump(THREE, scene) takes the loaded (and fitted) scene.
//   const G = grump(THREE, gltf.scene);  G.root = him (feet on y 0, looks to +z) · G.wheels = [small, middle, big] loose wheels, their upper side is y 0
//   G.far(0 | 1 | 2)            which distance is drawn
//   G.time(h, m)                the hands of the clock (they are his moustache): G.time(8, 20) hangs down, G.time(9, 15) is wide and straight. Any number works. Between a quarter past and a quarter to nothing of the long hand covers the eyes: G.time(3, 47.5)
//   G.feel(name)                puts him into one of FEEL at once · G.feel(name, k) goes k (0 … 1) of the way from where he is: call it in every picture with k = 1 - exp(-dt * 6)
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
  lid: [0.25, 0.25], low: [0, 0], slant: 0,                          // upper lids shut (0 … 1), lower lids up (0 … 1), slant of the lids (+ = angry)
  brow: [0, 0], browA: [0, 0],                                       // brows up by … metres; + degrees = angry (low in the middle)
  bell: [0, 0], ham: 0,                                              // bells hang out by … degrees, hammer to the side
  door: 0, bird: 0,                                                  // belly door open (0 … 1), the bird comes out by … metres (up to 2.2)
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
  scary: { h: 8, m: 20, z: 0.4, nod: 15, lean: 13, neck: 0.15, lid: [0.40, 0.40], low: [0.28, 0.28], slant: 24, look: [0, -0.9], pupil: [0.62, 0.62], brow: [-0.28, -0.28], browA: [28, 28], bell: [-12, -12], handL: [6.0, 8.6, 5.0], handR: [-6.0, 8.6, 5.0], aimL: [-0.35, 0.1, 1], aimR: [0.35, 0.1, 1], palmL: [-0.1, -1, 0], palmR: [0.1, -1, 0], curlL: 0.46, curlR: 0.46, pointL: 0.34, pointR: 0.34, bowL: 2.6, bowR: 2.6, outL: 22, outR: 22, footL: [2.0, 0, 0.3], footR: [-2.0, 0, 0.0] },
  dizzy: { h: 4, m: 52, nod: -4, tilt: -14, lean: -3, roll: 6, x: 0.3, lid: [0.05, 0.30], low: [0, 0.1], brow: [0.12, 0.0], browA: [-14, 8], bell: [30, -12], ham: -30, dizzy: 1, swirl: 40, handL: [6.6, 7.2, 1.6], handR: [-6.3, 5.6, 2.0], aimL: [0.8, 0.5, 0.2], aimR: [-0.7, -0.4, 0.5], palmL: [0.2, -1, 0.3], palmR: [0.3, -0.8, 0.6], curlL: 0.05, curlR: 0.12, pointL: 0, pointR: 0, bowL: -0.8, bowR: 1.2, footL: [2.1, 0.0, 0.5], footR: [-1.35, 0, -0.1], toeL: 14, outR: 28, tongue: 0, door: 0.35 },
  silly: { h: 7, m: 14, nod: -3, tilt: 12, turn: -7, roll: -4, lid: [0.0, 0.34], low: [0, 0.18], cross: 0.75, look: [0, 0.1], pupil: [1.25, 0.72], brow: [0.16, -0.10], browA: [-10, 12], bell: [52, -10], ham: 34, smile: 1, tongue: 1, tongueA: 14, door: 1, bird: 2.0, handL: [5.0, 9.4, 1.5], handR: [-5.9, 7.4, 2.0], aimL: [0.25, 1, 0.2], aimR: [-0.5, 1, 0.3], palmL: [-0.1, 0.1, 1], palmR: [0.1, 0.1, 1], curlL: 0, curlR: 0, pointL: -0.05, pointR: 0, bowL: 2.0, bowR: 1.4, footL: [1.9, 0, 0.1], footR: [-1.55, 0, 0.4], toeR: 22 },
  // quarter past nine: a wide straight moustache under free eyes. One foot in the air: he dances
  happy: { h: 9, m: 15, y: 0.15, nod: -6, tilt: -5, roll: 3, neck: 0.18, lid: [0.02, 0.02], low: [0.40, 0.40], look: [0, -0.1], pupil: [1.18, 1.18], brow: [0.12, 0.12], browA: [-11, -11], bell: [14, 14], ham: -18, smile: 1, door: 1, bird: 1.5, skirt: 11, handL: [6.2, 10.0, 1.2], handR: [-6.2, 9.3, 1.5], aimL: [0.45, 1, 0.1], aimR: [-0.45, 1, 0.1], palmL: [-0.2, 0, 1], palmR: [0.2, 0, 1], curlL: 0.04, curlR: 0.04, pointL: 0, pointR: 0, thumbL: -0.2, thumbR: -0.2, bowL: 1.8, bowR: 1.8, footL: [2.35, 0.75, 0.7], toeL: 26, outL: 26, footR: [-1.55, 0, 0.1] },
};

export function grump(THREE, scene) {
  const V = (x, y, z) => new THREE.Vector3(x, y, z), root = scene.getObjectByName('Grump'), N = {}, rest = {}, q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1), a = V(0, 0, 0), b = V(0, 0, 0), c = V(0, 0, 0), m4 = new THREE.Matrix4(), inv = new THREE.Matrix4();
  root.traverse((o) => { if (o.name) { N[o.name] = o; rest[o.name] = { p: o.position.clone(), q: o.quaternion.clone() }; } }); root.updateMatrixWorld(true);
  const p = JSON.parse(JSON.stringify(BASE)); let lod = 0;
  // the springs: straight along +y in the file, here every corner goes along a soft line from the shoulder to the wrist
  const L0 = 4.2, S = 20, springs = {};
  for (const k of ['L', 'R']) for (let d = 0; d < 3; d++) { const n = N[`arm${k}_${d}`]; if (!n) continue; const M = []; n.traverse((o) => o.isMesh && M.push(o)); inv.copy(N['arm' + k].matrixWorld).invert();
    springs[k + d] = M.map((o) => { const g = o.geometry.clone(), P = g.attributes.position, G = g.attributes.normal, m = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), nm = new THREE.Matrix3().getNormalMatrix(m), at = new Float32Array(P.count * 3), no = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { a.fromBufferAttribute(P, i).applyMatrix4(m).toArray(at, i * 3); a.fromBufferAttribute(G, i).applyMatrix3(nm).normalize().toArray(no, i * 3); }
      g.setAttribute('position', new THREE.BufferAttribute(at.slice(), 3)); g.setAttribute('normal', new THREE.BufferAttribute(no.slice(), 3)); g.attributes.position.setUsage(THREE.DynamicDrawUsage); g.attributes.normal.setUsage(THREE.DynamicDrawUsage); o.geometry = g; o.frustumCulled = false; let u = o; while (u !== N['arm' + k]) { u.position.set(0, 0, 0); u.quaternion.identity(); u.scale.set(1, 1, 1); u = u.parent; } return { g, at, no }; });
  }
  const F = Array.from({ length: S + 1 }, () => ({ c: V(0, 0, 0), x: V(0, 0, 0), t: V(0, 0, 0), z: V(0, 0, 0) }));
  function bend(k, from, to, dir, bow) {      // all in the space of root
    const s = k === 'L' ? 1 : -1, len = from.distanceTo(to), P1 = V(from.x + s * (0.9 + bow * 0.9), from.y - 0.15 * len, from.z + 0.1 * len), P2 = to.clone().addScaledVector(dir, -(0.35 + 0.22 * len)); P2.x += s * bow * 0.5;
    for (let i = 0; i <= S; i++) { const t = i / S, u = 1 - t, f = F[i]; f.c.set(0, 0, 0).addScaledVector(from, u * u * u).addScaledVector(P1, 3 * u * u * t).addScaledVector(P2, 3 * u * t * t).addScaledVector(to, t * t * t); f.t.set(0, 0, 0).addScaledVector(from, -u * u).addScaledVector(P1, u * u - 2 * u * t).addScaledVector(P2, 2 * u * t - t * t).addScaledVector(to, t * t).normalize(); const up = i ? F[i - 1].x : a.set(0, 0, 1).cross(f.t).normalize(); f.x.copy(up).addScaledVector(f.t, -up.dot(f.t)).normalize(); f.z.crossVectors(f.x, f.t); }
    // even steps along the line, so that the turns of the spring stay evenly wide
    const w = [0]; for (let i = 1; i <= S; i++) w.push(w[i - 1] + F[i].c.distanceTo(F[i - 1].c)); const map = (y) => { const d = Math.min(1, Math.max(0, y / L0)) * w[S]; let i = 0; while (i < S - 1 && w[i + 1] < d) i++; return [i, (d - w[i]) / (w[i + 1] - w[i])]; };
    for (const { g, at, no } of springs[k + lod] || []) { const P = g.attributes.position.array, G = g.attributes.normal.array; for (let j = 0; j < at.length; j += 3) { const [i, e] = map(at[j + 1]), A = F[i], B = F[i + 1], x = at[j], z = at[j + 2], nx = no[j], ny = no[j + 1], nz = no[j + 2]; for (const [h, o] of [['x', 0], ['y', 1], ['z', 2]]) { const mx = (v) => A[v][h] + (B[v][h] - A[v][h]) * e; P[j + o] = mx('c') + mx('x') * x + mx('z') * z; G[j + o] = mx('x') * nx + mx('t') * ny + mx('z') * nz; } } g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true; }
  }
  const put = (n, ax, deg) => N[n].quaternion.copy(rest[n].q).multiply(q0.setFromAxisAngle(ax, deg * RAD)), show = (n, v) => { if (N[n]) N[n].visible = v; };
  const G = { root, p, wheels: [1, 2, 3].map((i) => scene.getObjectByName('Wheel' + i)),
    far(d) { lod = d; scene.traverse((o) => { const m = /^(?!at_)[A-Za-z]+[123]?_([012])$/.exec(o.name); if (m) o.visible = +m[1] === d; }); return G; },
    time(h, m) { p.h = h; p.m = m; return G; },
    feel(name, k = 1) { const T = { ...BASE, ...FEEL[name] }; for (const n in T) { if (n === 'skirt' || n === 'cog' || n === 'key' || n === 'swirl') continue; if (Array.isArray(T[n])) p[n] = T[n].map((v, i) => p[n][i] + (v - p[n][i]) * k); else p[n] += (T[n] - p[n]) * k; } if (k === 1) { p.skirt = T.skirt; p.swirl = T.swirl; } return G; },
    at(i) { return N['at_' + i].getWorldPosition(V(0, 0, 0)); }, spot(n) { return N[n].getWorldPosition(V(0, 0, 0)); }, hand(k) { return N['hand' + k].localToWorld(V(0, 0.9, 0.3)); }, joint: (n) => N[n],
    set() {
      const P = (n, x, y, z) => N[n].position.set(rest[n].p.x + x, rest[n].p.y + y, rest[n].p.z + z), E = (n, x, y, z) => N[n].quaternion.setFromEuler(new THREE.Euler(x * RAD, y * RAD, z * RAD, 'YXZ'));
      P('hips', p.x, p.y, p.z); E('hips', p.lean, p.yaw, -p.roll); P('head', 0, p.neck, 0); E('head', p.nod, p.turn, -p.tilt); N.neck.scale.y = 1 + p.neck; E('neck', p.nod * 0.5, 0, -p.tilt * 0.5);
      E('skirt', 0, p.skirt, 0); E('cog', 0, 0, p.cog); E('key', 0, 0, p.key); put('hour', Z, -(p.h * 30 + p.m * 0.5)); put('minute', Z, -p.m * 6);
      ['L', 'R'].forEach((k, i) => { const s = i ? -1 : 1, d = p.dizzy > 0.5, z = p.pupil[i]; show('pupil' + k, !d); show('swirl' + k, d); E('pupil' + k, -p.look[1] * 24, p.look[0] * 26 - s * p.cross * 24, 0); N['pupil' + k].scale.set(z, z, 1 + 0.16 * (1 - z)); E('swirl' + k, 0, 0, s * p.swirl);
        N['lidT' + k].quaternion.setFromAxisAngle(Z, s * p.slant * RAD).multiply(q0.setFromAxisAngle(X, (-56 + 74 * p.lid[i]) * RAD)); N['lidB' + k].quaternion.setFromAxisAngle(Z, s * p.slant * 0.3 * RAD).multiply(q0.setFromAxisAngle(X, (58 - 44 * p.low[i]) * RAD));
        P('brow' + k, 0, p.brow[i], 0); E('brow' + k, 0, 0, s * p.browA[i]); put('bell' + k, Z, -s * p.bell[i]); put('door' + k, Y, s * p.door * 118); });
      put('hammer', Z, -p.ham); P('cuckoo', 0, 0.12 * p.bird, p.bird); show('cuckoo', p.door > 0.02);
      show('smile', p.smile > 0.03); N.smile.scale.set(0.6 + 0.4 * p.smile, Math.max(0.05, p.smile), 1); show('tongue', p.tongue > 0.03); N.tongue.scale.set(1, Math.max(0.05, p.tongue), 1); E('tongue', 0, 0, p.tongueA); show('stars', p.dizzy > 0.5); E('stars', 0, p.stars, 0);
      root.updateMatrixWorld(true); inv.copy(root.matrixWorld).invert();
      for (const k of ['L', 'R']) { const s = k === 'L' ? 1 : -1, w = V(...p['hand' + k]), y = V(...p['aim' + k]).normalize(), z = V(...p['palm' + k]); z.addScaledVector(y, -z.dot(y)).normalize(); const x = V(0, 0, 0).crossVectors(y, z), n = N['hand' + k];
        n.position.copy(w); n.quaternion.setFromRotationMatrix(m4.makeBasis(x, y, z)); const cu = p['curl' + k], po = p['point' + k]; E('fingers' + k, 6 + 82 * cu, 0, 0); E('fingersTip' + k, 10 + 88 * cu, 0, 0); E('index' + k, 3 + 85 * po, 0, 0); E('indexTip' + k, 8 + 90 * po, 0, 0); E('thumb' + k, 34 * p['thumb' + k], -s * 40 * p['thumb' + k], -s * 26 * p['thumb' + k]);
        const f = N['shoulder' + k].getWorldPosition(a.clone()).applyMatrix4(inv); N['arm' + k].position.set(0, 0, 0); N['arm' + k].quaternion.identity(); bend(k, f, w.clone().addScaledVector(y, -0.05), y, p['bow' + k]);
        // legs: from the hip to the ankle, as long as it takes
        const F_ = N['foot' + k], fp = p['foot' + k]; F_.position.set(...fp); F_.quaternion.setFromAxisAngle(Y, s * p['out' + k] * RAD).multiply(q0.setFromAxisAngle(X, -p['toe' + k] * RAD)); F_.updateMatrixWorld(true); const l = N['leg' + k], hips = N.hips; b.set(0, 0.92, 0).applyMatrix4(F_.matrixWorld); hips.worldToLocal(b).sub(l.position); c.copy(b).normalize(); l.quaternion.setFromUnitVectors(Y, c); l.scale.y = b.length() / 0.89; }
      root.updateMatrixWorld(true); return G;
    } };
  // no shadows of the face on the dial: they would look like more hands
  for (const n of ['hour', 'minute', 'browL', 'browR', 'lidTL', 'lidTR', 'lidBL', 'lidBR', 'smile', 'tongue', 'stars', 'swirlL', 'swirlR', 'pupilL', 'pupilR']) N[n].traverse((o) => { if (o.isMesh) { o.castShadow = false; o.userData.sh = 1; } });
  return G.far(0).feel('grumpy').set();
}
