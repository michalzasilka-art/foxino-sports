// points.mjs ride.glb out.json : the contact points (measure.mjs) + the exact rest TRS of the bike's nodes, for build_bike.py
import fs from 'fs';
import { measure } from './measure.mjs';
import { readGLB } from './glbio.mjs';
const [file, out] = process.argv.slice(2), { r } = await measure(file), { json } = readGLB(file), nodes = {};
for (const n of json.nodes) if (['mtb_bike', 'frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R', 'pegs'].includes(n.name)) nodes[n.name] = { t: n.translation || [0, 0, 0], r: n.rotation || [0, 0, 0, 1], s: n.scale || [1, 1, 1] };
const vec = (v) => (v && v.isVector3 ? v.toArray() : v);
const clean = JSON.parse(JSON.stringify(r, (k, v) => (v && typeof v === 'object' && 'x' in v && 'y' in v && 'z' in v && Object.keys(v).length === 3 ? [v.x, v.y, v.z] : v)));
fs.writeFileSync(out, JSON.stringify({ file, points: clean, nodes }, null, 1)); console.log('wrote', out);
