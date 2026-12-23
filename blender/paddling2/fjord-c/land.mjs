// The game's own land (sports/snow/pd2fjord.js), worked out in Node and written as plain numbers, so pictures of my models show what stands round them.
//   node land.mjs <out.json>
import fs from 'fs'; import { register } from 'module'; import { pathToFileURL, fileURLToPath } from 'url'; import path from 'path';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..'), U = pathToFileURL(ROOT).href;
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) { if (s.startsWith('/')) s = ${JSON.stringify(U)} + s; const r = await n(s, c); return r.url.startsWith('file:') && /\\.js/.test(r.url) ? { ...r, format: 'module' } : r; }`));
const any = () => new Proxy(function () {}, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : k === 'width' || k === 'height' ? 64 : k === 'data' ? new Uint8ClampedArray(4 * 512 * 512) : any()), apply: () => any(), set: () => true });
globalThis.document = { createElement: () => any(), createElementNS: () => any(), body: any(), head: any(), getElementById: () => null, documentElement: any() }; globalThis.window = globalThis; globalThis.innerWidth = 400; globalThis.innerHeight = 800; globalThis.addEventListener = () => {}; globalThis.ImageData = class { constructor(d) { this.data = d; } };
const THREE = await import(U + '/penalty/lib/three.module.min.js'), { makeFjord } = await import(U + '/sports/snow/pd2fjord.js'), C = await import(U + '/sports/snow/pd2course.js');
const scene = new THREE.Scene(), cone = (n) => { const m = new THREE.Mesh(new THREE.ConeGeometry(1.6, 6, 6).translate(0, 3, 0), new THREE.MeshBasicMaterial()); m.name = n; return m; };
const kit = new THREE.Group(); for (const n of ['spruce', 'spruce_b', 'spruce_c']) for (const l of ['', '_LOD1', '_LOD2', '_LOD3']) kit.add(cone(n + l));
const E = { THREE, scene, camera: new THREE.PerspectiveCamera(), renderer: any(), until: async () => {}, onDispose: () => {} };
let FJ; try { FJ = await makeFjord(E, { C, GL: { loadAsync: async () => ({ scene: kit }) }, low: false }); } catch (e) { console.log('land: stopped at', String(e.stack).split('\n').slice(0, 3).join(' | ')); }
const out = []; scene.updateMatrixWorld(true); scene.traverse((o) => { if (!o.isMesh || o.isInstancedMesh || !/^pd(Land|Peaks|IceEdge)/.test(o.name)) return; const g = o.geometry; out.push({ name: o.name, snow: /snow/i.test(o.material.userData.toy || '') || (o.material.defines && o.material.defines.TOY_SNOW != null), P: Array.from(g.attributes.position.array, (v) => +v.toFixed(2)), N: Array.from(g.attributes.normal.array, (v) => +v.toFixed(3)), C: Array.from(g.attributes.color.array, (v) => +v.toFixed(3)) }); });
fs.writeFileSync(process.argv[2], JSON.stringify(out)); console.log('land:', out.length, 'meshes', out.reduce((s, o) => s + o.P.length / 9, 0), 'triangles, snow', out.filter((o) => o.snow).length);
process.exit(0);
