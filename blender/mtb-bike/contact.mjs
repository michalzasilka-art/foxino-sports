// contact.mjs ride.glb [grips.json] -> qa_anim-style contact distances over every clip (30 samples per second).
// hands: the palm point (half way from the wrist bone to the middle-finger knuckle) to the grip centre, in fork_bars space;
// feet:  the ball of the foot (ToeBase bone) to the pedal top centre, in pedal space;
// seat:  the hips bone to the saddle top, in bike space.
// The grip / saddle / pedal points come from measure.mjs on the same file (or from the json given, to score a file against fixed points).
import fs from 'fs';
import { THREE } from './three_node.mjs';
import { measure } from './measure.mjs';

export async function contacts(file, fixed) {
  const { r, g } = await measure(file), P = fixed || r, sc = g.scene, by = (n) => sc.getObjectByName(n);
  const bone = (s) => { let b = null; sc.traverse((o) => { if (o.isBone && o.name.replace(/[:_]/g, '') === 'mixamorig' + s) b = o; }); return b; };
  const B = { lh: bone('LeftHand'), lm: bone('LeftHandMiddle1'), rh: bone('RightHand'), rm: bone('RightHandMiddle1'), lt: bone('LeftToeBase'), rt: bone('RightToeBase'), hips: bone('Hips') };
  const bike = by('mtb_bike'), fb = by('fork_bars'), pl = by('pedal_L'), pr = by('pedal_R');
  const V = (a) => new THREE.Vector3(...(Array.isArray(a) ? a : [a.x, a.y, a.z]));
  // the grip and pedal points move with their nodes: keep them in node-local space
  const restInv = (n) => new THREE.Matrix4().copy(n.matrixWorld).invert(), bikeW = bike.matrixWorld.clone();
  const toLocal = (n, pBike) => pBike.clone().applyMatrix4(bikeW).applyMatrix4(restInv(n));
  const gL = toLocal(fb, V(P.gripL)), gR = toLocal(fb, V(P.gripR)), sTop = V(P.saddleTop);
  const pTopL = toLocal(pl, V([P.pedal_L.meshCentre[0] ?? P.pedal_L.meshCentre.x, P.pedal_L.top, P.pedal_L.meshCentre[2] ?? P.pedal_L.meshCentre.z]));
  const pTopR = toLocal(pr, V([P.pedal_R.meshCentre[0] ?? P.pedal_R.meshCentre.x, P.pedal_R.top, P.pedal_R.meshCentre[2] ?? P.pedal_R.meshCentre.z]));
  const mixer = new THREE.AnimationMixer(sc), out = {};
  const w = (o) => new THREE.Vector3().setFromMatrixPosition(o.matrixWorld);
  const scale = new THREE.Vector3().setFromMatrixScale(bike.matrixWorld).x;   // report in metres of the file (bike scale included)
  for (const c of g.animations) {
    mixer.stopAllAction(); const a = mixer.clipAction(c); a.play();
    const n = Math.max(2, Math.round(c.duration * 30) + 1), rec = { handL: [], handR: [], footL: [], footR: [], seat: [] };
    for (let i = 0; i < n; i++) {
      mixer.setTime(c.duration * i / (n - 1) * 0.99999); sc.updateMatrixWorld(true);
      const palm = (h, m) => w(h).lerp(w(m), 0.5);
      const gLw = gL.clone().applyMatrix4(fb.matrixWorld), gRw = gR.clone().applyMatrix4(fb.matrixWorld);
      const pLw = pTopL.clone().applyMatrix4(pl.matrixWorld), pRw = pTopR.clone().applyMatrix4(pr.matrixWorld), sW = sTop.clone().applyMatrix4(bike.matrixWorld);
      const hl = palm(B.lh, B.lm), hr = palm(B.rh, B.rm);
      // the rider's left hand holds whichever grip is nearer at rest (bike-local -x is the rider's right after the 180 degree turn)
      rec.handL.push(Math.min(hl.distanceTo(gLw), hl.distanceTo(gRw))); rec.handR.push(Math.min(hr.distanceTo(gLw), hr.distanceTo(gRw)));
      rec.footL.push(Math.min(w(B.lt).distanceTo(pLw), w(B.lt).distanceTo(pRw))); rec.footR.push(Math.min(w(B.rt).distanceTo(pLw), w(B.rt).distanceTo(pRw)));
      rec.seat.push(w(B.hips).distanceTo(sW));
    }
    out[c.name] = rec;
  }
  return { r, out, scale };
}

if (process.argv[1] && process.argv[1].endsWith('contact.mjs') && process.argv[2] !== '--cmp') {
  const file = process.argv[2], fixed = process.argv[3] ? JSON.parse(fs.readFileSync(process.argv[3], 'utf8')) : null;
  const { out } = await contacts(file, fixed), row = {};
  for (const [k, rec] of Object.entries(out)) row[k] = Object.fromEntries(Object.entries(rec).map(([q, a]) => [q, `${(Math.min(...a) * 1000).toFixed(0)}-${(Math.max(...a) * 1000).toFixed(0)}mm`]));
  console.table(row);
}

// node contact.mjs --cmp old.glb new.glb : per clip, the worst change of each contact distance (new - old), in mm of the file
export async function compare(oldF, newF) {
  const A = await contacts(oldF), B = await contacts(newF), rows = {}, worst = {};
  for (const [clip, ra] of Object.entries(A.out)) {
    const rb = B.out[clip]; if (!rb) { rows[clip] = 'missing'; continue; }
    rows[clip] = {};
    for (const k of Object.keys(ra)) {
      let m = 0, at = 0; ra[k].forEach((v, i) => { const d = rb[k][i] - v; if (Math.abs(d) > Math.abs(m)) { m = d; at = i; } });
      rows[clip][k] = +(m * 1000).toFixed(1);
      if (!worst[k] || Math.abs(m) > Math.abs(worst[k].mm / 1000)) worst[k] = { mm: +(m * 1000).toFixed(1), clip, frame: at };
    }
  }
  return { rows, worst };
}
if (process.argv[2] === '--cmp') { const { rows, worst } = await compare(process.argv[3], process.argv[4]); console.table(rows); console.log('WORST', JSON.stringify(worst)); }
