// FOXINO SPORTS · PADDLING, the new one (23 Dec 2026, C1): Foxino as he always paddles here: his shipped body with the orange and purple kit (the file stays as it is), no tail as in all
// sports. New on him: the life jacket of the jet ski and the white and purple headband of the poster (models/paddling2/foxgear.glb, made by blender/paddling2/foxgear.cjs for this body).
//   const { g, R } = await loadFoxino(E, GL, { size, at });   g = his group (its origin is where he sits), R = the rower that moves him (pd2row.js)
import { makeFoxinoGLB } from '/penalty/foxino-glb.js?v=3';
import { applyToy, toyMaterial } from '../toy/toykit.js?v=3';
import { makeRower, MIXAMO } from './pd2row.js?v=1';

const KIT = { shirt: '#6a35c9', trim: '#ffffff', shorts: '#6a35c9', socks: '#ffffff', boots: '#ffc23a' };   // (as on the poster: purple shirt and shorts with a white edge; the orange is the life jacket)

// the tail goes: its triangles are left out, the hole behind him is closed with a flat piece in the colour round it, and what is left of its root moves with the hips
function noTail(THREE, m) {
  const g = m.geometry = m.geometry.clone(), P = g.attributes.position, I = g.index, J = g.attributes.skinIndex, W = g.attributes.skinWeight, names = m.skeleton.bones.map((b) => b.name.replace(/^mixamorig[:_]?/, '')), hips = names.indexOf('Hips'), n = P.count, own = new Array(n), tail = new Uint8Array(n);
  for (let v = 0; v < n; v++) { let b = 0, k = 0; for (let e = 0; e < 4; e++) if (W.getComponent(v, e) > b) { b = W.getComponent(v, e); k = J.getComponent(v, e); } own[v] = names[k]; const y = P.getY(v), z = P.getZ(v); tail[v] = /UpLeg|Hips/.test(own[v]) && z < 0.142 - Math.max(0, y - 0.4) * 0.2 && y > 0.05 && y < 0.47 ? 1 : 0; }
  const had = new Set();
  const key = (v) => `${Math.round(P.getX(v) * 1e4)},${Math.round(P.getY(v) * 1e4)},${Math.round(P.getZ(v) * 1e4)}`, keep = [], E1 = new Map(); for (let i = 0; i < I.count; i += 3) { const t = [I.getX(i), I.getX(i + 1), I.getX(i + 2)]; if (tail[t[0]] + tail[t[1]] + tail[t[2]] >= 1 && t.every((v) => /UpLeg|Hips/.test(own[v])) && (tail[t[0]] + tail[t[1]] + tail[t[2]] === 3 || P.getZ(t[0]) + P.getZ(t[1]) + P.getZ(t[2]) < 0.41)) continue; keep.push(...t); }
  for (let i = 0; i < keep.length; i += 3) for (let e = 0; e < 3; e++) { const a = keep[i + e], b = keep[i + (e + 1) % 3]; E1.set(`${key(a)}|${key(b)}`, [a, b]); }
  for (let i = 0; i < I.count; i += 3) for (let e = 0; e < 3; e++) had.add(`${key(I.getX(i + e))}|${key(I.getX(i + (e + 1) % 3))}`);
  const open = []; for (const [k, [a, b]] of E1) { const [x, y] = k.split('|'); if (!E1.has(`${y}|${x}`) && had.has(`${y}|${x}`) && P.getZ(a) < 0.2 && P.getY(a) > 0.25 && P.getY(a) < 0.5 && /UpLeg|Hips/.test(own[a])) open.push([a, b]); }
  // the hole is small and nearly flat: a fan closes it, with points of its own in the one colour of the shorts' front
  if (open.length > 2) { let f = 0, best = -9; for (let v = 0; v < n; v++) { const y = P.getY(v), s = P.getZ(v) - Math.abs(P.getX(v) - 0.074) * 3 - Math.abs(y - 0.38) * 3; if (/UpLeg|Hips/.test(own[v]) && s > best) { best = s; f = v; } } const add = []; for (let k = 1; k < open.length - 1; k++) add.push(open[k][1], open[k][0], open[0][0]);
    for (const name of Object.keys(g.attributes)) { const a = g.attributes[name], s = a.itemSize, b = new a.array.constructor((n + add.length) * s); for (let v = 0; v < n + add.length; v++) for (let e = 0; e < s; e++) b[v * s + e] = a.isInterleavedBufferAttribute ? a.data.array[(v < n ? v : /uv/.test(name) ? f : add[v - n]) * a.data.stride + a.offset + e] : a.array[(v < n ? v : /uv/.test(name) ? f : add[v - n]) * s + e]; g.setAttribute(name, new THREE.BufferAttribute(b, s, a.normalized)); } for (let k = 0; k < add.length; k++) keep.push(n + k); }
  g.setIndex(keep); return { cut: (I.count - keep.length) / 3, open: open.length, hips };
}

// he sits: the shorts' legs would stand open like bells. Their lower edge goes in towards the thigh (the points far from the leg's bone, from the middle of the shorts down)
function hems(THREE, m) {
  const g = m.geometry, P = g.attributes.position, J = g.attributes.skinIndex, W = g.attributes.skinWeight, B = m.skeleton.bones, name = (b) => b.name.replace(/^mixamorig[:_]?/, ''), at = (n) => { const i = B.findIndex((b) => name(b) === n); return new THREE.Vector3().setFromMatrixPosition(m.skeleton.boneInverses[i].clone().invert()); }, p = new THREE.Vector3(), q = new THREE.Vector3(); let n = 0;
  for (const s of ['Left', 'Right']) { const a = at(s + 'UpLeg'), d = at(s + 'Leg').sub(a), L = d.length(), hip = at('Hips'); d.divideScalar(L); for (let v = 0; v < P.count; v++) { p.fromBufferAttribute(P, v); if ((p.x - hip.x) * (a.x - hip.x) <= 0) continue; let b = 0, k = 0; for (let e = 0; e < 4; e++) if (W.getComponent(v, e) > b) { b = W.getComponent(v, e); k = J.getComponent(v, e); } if (!/UpLeg|Hips/.test(name(B[k]))) continue; q.copy(p).sub(a); const t = q.dot(d) / L; if (t < 0.12 || t > 1.08) continue; q.addScaledVector(d, -t * L); q.z += 0.014 * Math.min(1, Math.max(0, (t - 0.12) / 0.5)); const r = q.length(), R0 = 0.044; if (r <= R0) continue; const u = Math.min(1, (t - 0.12) / 0.5), f = (R0 + (r - R0) * (1 - 0.9 * u * u * (3 - 2 * u))) / r; p.addScaledVector(q, f - 1); P.setXYZ(v, p.x, p.y, p.z); n++;
      const li = B.findIndex((b) => name(b) === s + 'UpLeg'), w = Math.min(1, (t - 0.12) / 0.16); let own = 0; for (let e = 0; e < 4; e++) if (J.getComponent(v, e) === li) own += W.getComponent(v, e); const to = own + (1 - own) * w; let slot = -1, small = 9, si = 0; for (let e = 0; e < 4; e++) { if (J.getComponent(v, e) === li && slot < 0) slot = e; if (W.getComponent(v, e) < small) { small = W.getComponent(v, e); si = e; } } if (slot < 0) { slot = si; J.setComponent(v, slot, li); W.setComponent(v, slot, 0); } let rest = 0; for (let e = 0; e < 4; e++) if (e !== slot) rest += W.getComponent(v, e); for (let e = 0; e < 4; e++) W.setComponent(v, e, e === slot ? to : rest > 0 ? W.getComponent(v, e) / rest * (1 - to) : 0);   // (and it goes along with the thigh)
    } }
  P.needsUpdate = J.needsUpdate = W.needsUpdate = true; g.computeBoundingSphere(); return n;
}

export async function loadFoxino(E, GL, { size = 1.9, y = 0, z = 0 } = {}) {
  const { THREE } = E, [f, gear] = await Promise.all([GL.loadAsync('/penalty/models/foxino-football.glb?v=1'), GL.loadAsync('models/paddling2/foxgear.glb?v=1')]), raw = f.scene; raw.updateMatrixWorld(true); const fox = makeFoxinoGLB(raw); try { const K = {}; for (const k in KIT) { const c = new THREE.Color(KIT[k]).convertLinearToSRGB(); K[k] = c; } await fox.setKit(K); /* (the paint is mixed in screen colours) */ } catch (e) { /* (the football kit stays) */ }
  let body = null; raw.traverse((o) => { if (o.isSkinnedMesh) body = o; }); const map = body.material.map; if (map) map.colorSpace = THREE.SRGBColorSpace; const info = noTail(THREE, body); info.hems = hems(THREE, body); body.material = toyMaterial('plastic', { map, kick: 0.9, cap: 0.12 });
  // jacket and headband: on his own skeleton
  let gm = null; gear.scene.traverse((o) => { if (o.isMesh) gm = o; }); const wear = new THREE.SkinnedMesh(gm.geometry, toyMaterial('plastic', { vertexColors: true, kick: 0.9 })); wear.name = 'pdWear'; body.parent.add(wear); wear.position.copy(body.position); wear.quaternion.copy(body.quaternion); wear.scale.copy(body.scale); wear.updateMatrixWorld(true); wear.bind(body.skeleton, body.bindMatrix.clone());
  for (const m of [body, wear]) { m.castShadow = true; m.frustumCulled = false; }
  // his origin = where he sits; fingers closed round the shaft
  const G = new THREE.Group(), root = fox.root; G.add(root); G.updateMatrixWorld(true); const by = {}; raw.traverse((b) => { if (b.isBone) by[b.name.replace(/^mixamorig[:_]?/, '')] = b; }); const p = new THREE.Vector3().setFromMatrixPosition(by.Hips.matrixWorld); root.position.sub(p).add(new THREE.Vector3(0, 0.1, 0)); G.scale.setScalar(size); G.position.set(0, y, z);
  G.updateMatrixWorld(true); const q = new THREE.Quaternion(), wp = (n) => new THREE.Vector3().setFromMatrixPosition(by[n].matrixWorld); for (const s of ['Left', 'Right']) { const H = wp(s + 'Hand'), al = wp(s + 'HandMiddle1').sub(H).normalize(), ac = wp(s + 'HandIndex1').sub(wp(s + 'HandPinky1')).normalize(), pal = al.clone().cross(ac); if (pal.x * (s === 'Left' ? -1 : 1) < 0) pal.negate(); const ax = al.clone().cross(pal).normalize();   // (round this axis a finger bends towards the palm)
    const L = []; for (const n in by) { const h = new RegExp(`^${s}Hand(Index|Middle|Ring|Pinky)([123])$`).exec(n); if (h) L.push([by[n], ax.clone().applyQuaternion(by[n].getWorldQuaternion(q).clone().invert()), [0, 1.1, 1.45, 0.9][+h[2]]]); } const th = by[s + 'HandThumb2']; if (th) L.push([th, ax.clone().applyQuaternion(th.getWorldQuaternion(q).clone().invert()), 0.5]); for (const [b, a, k] of L) b.quaternion.multiply(q.setFromAxisAngle(a, k)); }
  const R = makeRower(THREE, G, MIXAMO, { size: 1.12 }); R.sit(); return { g: G, R, body, wear, info };
}
void applyToy;
